"""Read ruled tables and straight-arrow flowcharts from rendered PDF pages."""

import csv
import io
from itertools import combinations
import os
import subprocess

import cv2
import numpy as np
import pymupdf


DPI = 180
NODE_BORDER = 9


def run_ocr(image, language, tessdata, mode, output="txt"):
    _, png = cv2.imencode(".png", image)
    command = ["tesseract", "stdin", "stdout", "-l", language, "--dpi", str(DPI), "--psm", str(mode)]
    if tessdata:
        command.extend(["--tessdata-dir", tessdata])
    if output != "txt":
        command.append(output)
    environment = os.environ.copy()
    environment.setdefault("OMP_THREAD_LIMIT", "1")
    result = subprocess.run(command, input=png.tobytes(), capture_output=True, env=environment)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    text = result.stdout.decode("utf-8")
    return text.strip() if output == "txt" else text


def contains(box, x, y):
    left, top, right, bottom = box
    return left <= x < right and top <= y < bottom


def box_distance(box, point):
    x, y = point
    x0, y0, x1, y1 = box
    return np.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


def boxed_regions(mask):
    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return []
    boxes = []
    for contour, relation in zip(contours, hierarchy[0]):
        x, y, w, h = cv2.boundingRect(contour)
        if relation[3] >= 0 and w >= 28 and h >= 22 and cv2.contourArea(contour) >= 0.48 * w * h:
            boxes.append((x, y, x + w, y + h))
    return sorted(boxes, key=lambda box: (box[1], box[0]))


def grid_tables(ink):
    horizontal = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((1, 36), np.uint8))
    vertical = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((26, 1), np.uint8))
    grid = cv2.dilate(horizontal | vertical, np.ones((3, 3), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(grid)
    tables = []
    for index in range(1, count):
        x, y, w, h, _ = stats[index]
        if w < 75 or h < 50:
            continue
        local = (labels[y:y+h, x:x+w] == index).astype(np.uint8)
        # A ruled table may leave its left and right sides open. Close them only
        # when several independent horizontal rules reach both outer edges.
        crossings = np.flatnonzero(
            local[:, :8].any(axis=1) & local[:, -8:].any(axis=1)
            & (local.sum(axis=1) >= 0.85 * w)
        )
        if len(crossings) and np.count_nonzero(np.diff(crossings) > 8) >= 2:
            local[crossings[0]:crossings[-1]+1, (0, w-1)] = 1
        cells = [(a+x, b+y, c+x, d+y) for a, b, c, d in boxed_regions(local)]
        rows = boundaries(cells, 1, 3)
        columns = boundaries(cells, 0, 2)
        if len(cells) >= 3 and len(rows) >= 3 and len(columns) >= 3:
            tables.append(((int(x), int(y), int(x+w), int(y+h)), rows, columns, cells))
    return tables


def boundaries(cells, start, end):
    # A ruled boundary can have two edges a few pixels apart.
    marks = []
    for value in sorted(cell[index] for cell in cells for index in (start, end)):
        if marks and value - marks[-1][-1] <= 10:
            marks[-1].append(value)
        else:
            marks.append([value])
    return [sum(group) / len(group) for group in marks]


def arrow_edges(ink, boxes):
    connectors = ink.copy()
    for x, y, right, bottom in boxes:
        connectors[max(0, y-NODE_BORDER):bottom+NODE_BORDER,
                   max(0, x-NODE_BORDER):right+NODE_BORDER] = 0
    count, labels, stats, _ = cv2.connectedComponentsWithStats(connectors)
    edges = set()
    unresolved = 0
    recognized = np.zeros_like(ink)
    for index in range(1, count):
        x, y, w, h, area = stats[index]
        if max(w, h) < 22 or area < 25 or area > 30 * max(w, h):
            continue
        py, px = np.nonzero(labels[y:y+h, x:x+w] == index)
        points = np.column_stack((px+x, py+y))
        _, spread, axes = np.linalg.svd(points - points.mean(axis=0), full_matrices=False)
        if spread[0] < 3 * spread[1]:
            continue
        along, across = (points @ axes.T).T
        ends = [points[along.argmin()], points[along.argmax()]]
        nodes = [min(range(len(boxes)), key=lambda i: box_distance(boxes[i], end)) for end in ends]
        if nodes[0] == nodes[1] or any(box_distance(boxes[i], end) > 28 for i, end in zip(nodes, ends)):
            continue
        length = np.ptp(along)
        band = min(45, length * 0.40)
        widths = [
            np.ptp(across[along <= along.min()+band]),
            np.ptp(across[along >= along.max()-band]),
        ]
        if max(widths) < 6 or abs(widths[0] - widths[1]) < 4:
            unresolved += 1
            continue
        head = int(widths[1] > widths[0])
        edges.add((nodes[1-head]+1, nodes[head]+1))
        recognized[y:y+h, x:x+w][labels[y:y+h, x:x+w] == index] = 255
    for first, second in combinations(range(len(boxes)), 2):
        if (first+1, second+1) in edges or (second+1, first+1) in edges:
            continue
        for vertical in (False, True):
            raster = ink.T if vertical else ink
            mask = recognized.T if vertical else recognized
            a, b = boxes[first], boxes[second]
            if vertical:
                a, b = (a[1], a[0], a[3], a[2]), (b[1], b[0], b[3], b[2])
            left, right = (a, b) if a[0] < b[0] else (b, a)
            left_id, right_id = (first+1, second+1) if a[0] < b[0] else (second+1, first+1)
            start, end = left[2], right[0]
            centers = [(box[1]+box[3])//2 for box in (left, right)]
            if not 12 <= end-start <= 65 or abs(centers[0]-centers[1]) > 10:
                continue
            mid = sum(centers)//2
            patch = raster[max(0, mid-11):mid+12, start:end]
            widths = np.count_nonzero(patch, axis=0)
            # Disregard node borders, which run the full height of this strip.
            widths[widths > 0.7*patch.shape[0]] = 0
            if np.count_nonzero(widths) < 0.70 * len(widths):
                continue
            band = max(4, len(widths)//4)
            # A single wide column at the boundary may be part of a node border.
            left_width = sorted(widths[:band])[-2]
            right_width = sorted(widths[-band:])[-2]
            shaft = np.median(widths[band:-band])
            if max(left_width, right_width) >= shaft+3 and abs(left_width-right_width) >= 3:
                edge = (left_id, right_id) if right_width > left_width else (right_id, left_id)
                edges.add(edge)
                mask[max(0, mid-11):mid+12, start:end] = patch
            else:
                unresolved += 1
    return sorted(edges), unresolved, recognized


def flow_order(node_count, edges):
    """Group nodes by traversal step; a cycle has no topological order."""
    predecessors = {node: set() for node in range(1, node_count+1)}
    for source, target in edges:
        predecessors[target].add(source)
    steps = []
    while predecessors:
        ready = sorted(node for node, incoming in predecessors.items() if not incoming)
        if not ready:
            return None
        steps.append(ready)
        for node in ready:
            del predecessors[node]
        for incoming in predecessors.values():
            incoming.difference_update(ready)
    return steps


def parse_hybrid_page(page, language, tessdata):
    scale = DPI / 72
    pixmap = page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY, alpha=False)
    gray = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.width)
    ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 13)
    words = []
    word_lines = []
    for word in page.get_text("words"):
        text = word[4].replace("\ufffd", "").replace("\x00", "")
        if text.strip():
            rect = pymupdf.Rect(word[:4]) * page.rotation_matrix
            words.append((tuple(int(coordinate * scale) for coordinate in rect), text))
            word_lines.append(tuple(word[5:7]))

    def bbox(box):
        return [round(float(coordinate) / scale, 2) for coordinate in box]

    used = set()

    def read_box(box):
        selected = [
            i for i, ((x, y, right, bottom), _) in enumerate(words)
            if contains(box, (x+right)/2, (y+bottom)/2)
        ]
        if selected:
            used.update(selected)
            # Read the original PDF text with its line breaks.
            clip = pymupdf.Rect(bbox(box)) * page.derotation_matrix
            text = page.get_text("text", clip=clip, sort=True).strip()
            return text or " ".join(words[i][1] for i in selected), "embedded_text"
        x, y, right, bottom = box
        crop = cv2.copyMakeBorder(gray[y+2:bottom-2, x+2:right-2], 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=255)
        return run_ocr(crop, language, tessdata, 6), "ocr"

    content = []
    remaining = ink.copy()
    for box, rows, columns, cells in grid_tables(ink):
        records = []
        occupied = set()
        for cell in cells:
            r0, r1 = (min(range(len(rows)), key=lambda i: abs(rows[i]-cell[j])) for j in (1, 3))
            c0, c1 = (min(range(len(columns)), key=lambda i: abs(columns[i]-cell[j])) for j in (0, 2))
            slots = {(r, c) for r in range(r0, r1) for c in range(c0, c1)}
            if not slots or occupied & slots:
                continue
            occupied.update(slots)
            records.append(dict(row=r0+1, column=c0+1, row_span=r1-r0, column_span=c1-c0,
                                pixel_box=cell))
        expected = (len(rows)-1)*(len(columns)-1)
        if len(occupied) < 0.60 * expected:
            continue
        for record in records:
            cell = record.pop("pixel_box")
            text, method = read_box(cell)
            record.update(text=text, extraction_method=method, bbox=bbox(cell))
        complete = len(occupied) == expected
        content.append(dict(type="table", bbox=bbox(box), row_count=len(rows)-1,
                            column_count=len(columns)-1, cells=records, review_required=not complete))
        x, y, right, bottom = box
        remaining[y:bottom, x:right] = 0

    boxes = [box for box in boxed_regions(remaining) if box[2]-box[0] >= 45 and box[3]-box[1] >= 30]
    if len(boxes) >= 2:
        edges, unresolved, connectors = arrow_edges(remaining, boxes)
        if edges or unresolved:
            nodes = []
            for index, box in enumerate(boxes, start=1):
                text, method = read_box(box)
                nodes.append(dict(id=index, text=text, extraction_method=method, bbox=bbox(box)))
                x, y, right, bottom = box
                remaining[max(0, y-NODE_BORDER):bottom+NODE_BORDER,
                          max(0, x-NODE_BORDER):right+NODE_BORDER] = 0
            remaining[connectors != 0] = 0
            linked = {node for edge in edges for node in edge}
            needs_review = bool(unresolved or len(linked) < len(nodes))
            content.append(dict(type="flowchart", nodes=nodes,
                                edges=[{"source": a, "target": b} for a, b in edges],
                                node_order=None if needs_review else flow_order(len(nodes), edges),
                                review_required=needs_review))

    if words:
        if not used:
            text = page.get_text("text")
        else:
            lines = {}
            for index, ((_, word), line) in enumerate(zip(words, word_lines)):
                if index not in used:
                    lines.setdefault(line, []).append(word)
            text = "\n".join(" ".join(line) for line in lines.values())
        if text.strip():
            content.insert(0, dict(type="text", extraction_method="embedded_text", text=text))
        for (x, y, right, bottom), _ in words:
            remaining[max(0,y-3):bottom+3, max(0,x-3):right+3] = 0

    if cv2.countNonZero(remaining) >= 30:
        # Apply OCR to only the remaining ink, then accept a single coherent block.
        image = 255 - remaining
        tsv = run_ocr(image, language, tessdata, 3, "tsv")
        recognized = [row for row in csv.DictReader(io.StringIO(tsv), delimiter="\t")
                      if row.get("level") == "5" and (row.get("text") or "").strip()]
        blocks = {row["block_num"] for row in recognized}
        for row in recognized:
            x, y, w, h = (int(row[key]) for key in ("left", "top", "width", "height"))
            remaining[max(0,y-3):y+h+3, max(0,x-3):x+w+3] = 0
        _, _, stats, _ = cv2.connectedComponentsWithStats(remaining)
        has_graphics = any(w >= 45 and h >= 30 and area >= 180 for _, _, w, h, area in stats[1:])
        if len(blocks) == 1 and not has_graphics and not boxes:
            lines = {}
            for row in recognized:
                lines.setdefault((row["par_num"], row["line_num"]), []).append(row["text"])
            text = "\n".join(" ".join(line) for line in lines.values())
            content.append(dict(type="text", extraction_method="ocr", text=text))
        elif has_graphics or recognized:
            content.append(dict(type="unclassified", review_required=True))
    return content
