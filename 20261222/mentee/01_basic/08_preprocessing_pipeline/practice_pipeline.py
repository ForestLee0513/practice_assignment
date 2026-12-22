"""Process the supplementary practice_data inputs as review candidates."""
import argparse
from collections import Counter
from pathlib import Path
import shutil
import tempfile

import numpy as np
import pymupdf

from common.plotting import plt, save_plot
from common.runtime import (
    CLASS_BY_ID, CLASS_NAMES, ROOT, load_stage, read_csv, read_json, safe_child,
    sha256, file_hashes, write_csv, write_json, write_jsonl,
)

DEFAULT_RAW = ROOT.parents[1] / 'practice_data'
FLOW = ['raw', 'inspect / route', 'parse / decode', 'validate / export']
DOCUMENT_ROUTES = {
    'documents/two_columns.pdf': 'pdf',
    'documents/scan.pdf': 'pdf',
    'documents/bulletin.html': 'html',
    'documents/review.xlsx': 'excel',
}
OCR_IMAGES = ('clean', 'blur', 'tilt', 'noise')


def inspect_sources(raw):
    routes = DOCUMENT_ROUTES | {
        f'documents/ocr/{name}.png': 'ocr_sample' for name in OCR_IMAGES
    } | {
        'documents/ocr/reference.txt': 'ocr_reference',
        'vision/sources.csv': 'vision_index',
    }
    source_rows = read_csv(raw / 'vision/sources.csv')
    photos = {}
    for row in source_rows:
        label = row['class']
        path = f"data/train/{label}/{row['ImageID']}.jpg"
        if label not in CLASS_NAMES or row['split'] != 'train' or row['path'] != path:
            raise ValueError(f'사진 출처표의 경로 또는 분류 오류: {row["path"]}')
        relative = f'vision/{path}'
        if relative in photos:
            raise ValueError(f'사진 경로 중복: {relative}')
        photos[relative] = row
        routes[relative] = 'photo'
    if Counter(r['class'] for r in photos.values()) != dict.fromkeys(CLASS_NAMES, 120):
        raise ValueError('출처표의 클래스별 사진 수가 120장과 다릅니다.')
    if {p.relative_to(raw).as_posix() for p in (raw / 'vision/data/train').rglob('*.jpg')} != photos.keys():
        raise ValueError('출처표와 훈련용 JPEG 목록이 다릅니다.')
    inventory = []
    for relative, route in sorted(routes.items()):
        path = safe_child(raw, relative)
        digest = sha256(path)
        if route == 'photo' and digest != photos[relative]['sha256']:
            raise ValueError(f'사진 원천 해시 불일치: {relative}')
        inventory.append({'path': relative, 'route': route, 'bytes': path.stat().st_size, 'sha256': digest})
    if len({r['sha256'] for r in photos.values()}) != len(photos):
        raise ValueError('사진 출처표에 동일한 파일 해시가 있습니다.')
    return inventory, photos


def compare_ocr(ocr, rgb, tessdata, reference=''):
    gray, threshold, binary = ocr.preprocess_rgb(rgb)
    results = [
        ocr.recognize(reference, pixels, method, tessdata=tessdata)
        for method, pixels in (('gray', gray), ('otsu', binary))
    ]
    return {'threshold': float(threshold), 'results': results}


def parse_pdfs(raw, work, inventory, ocr, tessdata):
    module = load_stage(2)
    documents = []
    routes = []
    for item in inventory:
        if item['route'] != 'pdf':
            continue
        path = safe_child(raw, item['path'])
        with pymupdf.open(path) as pdf:
            if not pdf.is_pdf or pdf.needs_pass or not len(pdf):
                raise ValueError(f'PDF를 읽을 수 없습니다: {path.name}')
            pdf_type, page_texts = module.classify_pdf(pdf)
            pages = []
            for page, text in zip(pdf, page_texts):
                number = page.number + 1
                metadata = {'page_number': number}
                parser = 'PyMuPDF'
                if not text.strip():
                    pixmap = page.get_pixmap(dpi=300, colorspace=pymupdf.csRGB, alpha=False)
                    rgb = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(
                        pixmap.height, pixmap.width, 3
                    )
                    evidence = compare_ocr(ocr, rgb, tessdata)
                    # Prefer the Otsu result and use grayscale when Otsu returns no text.
                    gray, otsu = evidence['results']
                    selected = otsu if otsu['text'] else gray
                    text = selected['text']
                    metadata.update(ocr=evidence, selected_method=selected['method'])
                    parser = 'PyMuPDF/OpenCV/pytesseract'
                if not text.strip():
                    raise ValueError(f'PDF 페이지 텍스트 없음: {path.name} {number}쪽')
                pages.append(metadata | {'text': text})
                documents.append({
                    'document_id': item['sha256'], 'source_sha256': item['sha256'],
                    'source_file': path.name, 'source_path': item['path'], 'page_number': number,
                    'content_type': 'page_text', 'parser': parser, 'text': text, 'status': 'review_required',
                })
        methods = {'image': 'ocr', 'vector': 'embedded_text', 'hybrid': 'mixed'}
        route = {'path': item['path'], 'pdf_type': pdf_type, 'method': methods[pdf_type], 'pages': len(pages)}
        routes.append(route)
        write_json(work / f'{path.stem}.json', route | {'pages': pages})
    return documents, routes


def decode_images(raw, work, inventory, photos, size, mode, ocr, tessdata):
    module = load_stage(5)
    images, labels, samples = [], [], []
    reference = ' '.join((raw / 'documents/ocr/reference.txt').read_text(encoding='utf-8').split())
    for item in inventory:
        if item['route'] not in ('photo', 'ocr_sample'):
            continue
        source = item['path']
        rgb = module.read_rgb(safe_child(raw, source))
        if item['route'] == 'ocr_sample':
            samples.append({
                'path': source, 'shape': list(rgb.shape), 'dtype': str(rgb.dtype),
                'reference': reference, **compare_ocr(ocr, rgb, tessdata, reference),
            })
            continue
        row = photos[source]
        relative = Path('images') / row['class'] / Path(source).with_suffix('.png').name
        target = work / relative
        pixels = module.image_transform(rgb, size, mode)
        module.save_rgb(target, pixels)
        restored = module.read_rgb(target)
        if restored.shape != (size, size, 3) or restored.dtype != np.uint8 or not np.array_equal(restored, pixels):
            raise ValueError(f'PNG 저장 검증 오류: {source}')
        images.append({
            'path': relative.as_posix(), 'source_path': source, 'source_sha256': item['sha256'],
            'output_sha256': sha256(target), 'original_shape': list(rgb.shape),
            'shape': list(restored.shape), 'dtype': str(restored.dtype), 'mode': mode,
        })
        labels.append({
            'path': relative.as_posix(), 'source_path': source, 'class_id': CLASS_NAMES.index(row['class']),
            'label': row['class'], 'source_sha256': item['sha256'], 'review_status': 'review_required',
            'training_approved': False,
        })
    return images, labels, samples


def verify_sources(raw, inventory):
    for item in inventory:
        if sha256(safe_child(raw, item['path'])) != item['sha256']:
            raise ValueError(f'원천 변경 감지: {item["path"]}')


def run_practice(raw=DEFAULT_RAW, output_root=None, tessdata=None):
    raw = Path(raw).resolve()
    parent = Path(output_root or ROOT / '08_preprocessing_pipeline/outputs')
    parent.mkdir(parents=True, exist_ok=True)
    cfg = read_json(ROOT / 'project.json')
    size, mode = cfg['image_size'], cfg['image_mode']
    chunk_size, overlap = cfg['chunk_size'], cfg['overlap']

    print(f'[raw] {raw}', flush=True)
    inventory, photos = inspect_sources(raw)
    print(f'[inspect / route] {len(inventory)} sources', flush=True)
    work = Path(tempfile.mkdtemp(prefix='.practice_', dir=parent))
    try:
        print('[parse / decode] PDF, HTML, Excel, images', flush=True)
        pdf_work = work / 'pdf_extraction'
        pdf_work.mkdir()
        ocr = load_stage(4)
        environment = ocr.check_tesseract(tessdata)
        if not environment['available']:
            raise RuntimeError(f'OCR 실행 불가: {environment["reason"]}')
        documents, pdf_routes = parse_pdfs(raw, pdf_work, inventory, ocr, tessdata)
        formats = load_stage(3)
        html_path = raw / 'documents/bulletin.html'
        html = formats.parse_html(html_path)
        table_blocks = [block for block in html['blocks'] if block['tag'] == 'table']
        html.update(source_path='documents/bulletin.html',
                    text='\n'.join(block['text'] for block in html['blocks'] if block['tag'] != 'table'),
                    blocks=[block for block in html['blocks'] if block['tag'] != 'table'])
        documents.append(html)
        excel = formats.parse_review_excel(raw / 'documents/review.xlsx')
        images, labels, samples = decode_images(raw, work, inventory, photos, size, mode, ocr, tessdata)

        print('[validate / export]', flush=True)
        chunking = load_stage(7)
        chunks = [chunk for document in documents for chunk in chunking.chunk_text(document, chunk_size, overlap)]
        errors = chunking.validate_chunks(documents, chunks, chunk_size, overlap)
        if errors or not chunks or any(not doc['text'].strip() for doc in documents):
            raise ValueError(f'문서 또는 Chunk 검증 오류: {errors}')
        image_sources = {r['path']: r['source_sha256'] for r in images}
        if len(image_sources) != len(photos) or len(images) != len(labels) or any(
            image_sources.get(r['path']) != r['source_sha256'] or CLASS_BY_ID[r['class_id']] != r['label']
            for r in labels
        ):
            raise ValueError('이미지와 라벨의 무결성 또는 분류 불일치')
        verify_sources(raw, inventory)
        result = {
            'status': 'review_required', 'errors': [], 'training_approved': False,
            'pdf_pages': len(documents) - 1, 'html_documents': 1,
            'document_records': len(documents), 'chunks': len(chunks),
            'excel_rows': len(excel['category']), 'html_tables': len(table_blocks),
            'images': len(images), 'ocr_samples': len(samples),
            'empty_chunks': 0, 'trace_errors': 0, 'raw_unchanged': True,
            'review': ['PDF 읽기 순서 및 OCR 텍스트', '이미지 라벨 및 공개 이용 조건'],
        }
        write_json(work / 'source_inventory.json', inventory)
        write_json(work / 'pdf_routes.json', pdf_routes)
        write_jsonl(work / 'documents.jsonl', documents)
        write_jsonl(work / 'chunks.jsonl', chunks)
        write_json(work / 'html_tables.json', table_blocks)
        write_json(work / 'review_categories.json', excel)
        write_jsonl(work / 'excel_records.jsonl', excel['category'])
        write_json(work / 'ocr_samples.json', samples)
        write_json(work / 'ocr_environment.json', environment)
        write_json(work / 'image_manifest.json', images)
        write_json(work / 'label_manifest.json', labels)
        write_csv(work / 'labels.csv', list(labels[0]), [list(r.values()) for r in labels])
        shutil.copy2(raw / 'vision/sources.csv', work / 'vision_sources.csv')
        write_json(work / 'quality_report.json', result)
        write_csv(work / 'validation_results.csv', ['check', 'status'], [
            ('source_hashes', 'pass'), ('pdf_pages_and_text', 'pass'),
            ('chunk_trace_and_coverage', 'pass'), ('png_round_trip_and_labels', 'pass'),
            ('manual_review', 'review_required'),
        ])
        chunking.plot_lengths(chunks, work / 'figures/chunk_lengths.png', chunk_size, overlap)
        fig, (document_ax, image_ax) = plt.subplots(1, 2, figsize=(9, 3.5), layout='constrained')
        document_bars = document_ax.bar(
            ['PDF pages', 'HTML docs', 'Excel rows', 'Chunks'],
            [result['pdf_pages'], result['html_documents'], result['excel_rows'], result['chunks']],
        )
        image_bars = image_ax.bar(['Animal photos', 'OCR samples'], [len(images), len(samples)])
        for ax, bars in ((document_ax, document_bars), (image_ax, image_bars)):
            ax.bar_label(bars)
            ax.margins(y=0.17)
        save_plot(fig, work / 'figures/pipeline_counts.png')
        write_json(work / 'preprocessing_manifest.json', {
            'profile': 'practice_data', 'flow': FLOW, 'quality': result, 'config': cfg,
            'outputs': file_hashes(work),
        })
        out = parent / work.name.removeprefix('.')
        work.rename(out)
        with tempfile.NamedTemporaryFile(dir=parent, prefix='.latest_', delete=False) as handle:
            pointer = Path(handle.name)
        try:
            write_json(pointer, {'run': out.name})
            pointer.replace(parent / 'latest.json')
        finally:
            pointer.unlink(missing_ok=True)
        print(f'OUTPUT: {out}')
        return out, result
    finally:
        if work.exists():
            shutil.rmtree(work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=DEFAULT_RAW)
    parser.add_argument('--tessdata', help='Tesseract language data directory')
    parser.add_argument('--course-defaults', action='store_true',
                        help='Run the original exercise with semester_02_datasets')
    args = parser.parse_args()
    if args.course_defaults:
        load_stage(8).run_pipeline()
    else:
        _, result = run_practice(args.raw, tessdata=args.tessdata)
        print(result)
