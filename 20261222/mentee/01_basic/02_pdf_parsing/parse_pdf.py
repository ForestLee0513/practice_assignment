"""Classify PDFs and save their page text as JSON."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import pymupdf


DATA_DIR = Path(__file__).resolve().parent / "data"
SCAN_IMAGE_COVERAGE = 0.5
sys.path.insert(0, str(DATA_DIR.parent.parent))


def classify_pdf(document):
    page_texts = []
    has_text = False
    has_scan = False

    for page in document:
        # Ignore decoding placeholders and whitespace when looking for readable text.
        text = page.get_text("text")
        readable = bool(text.replace("\ufffd", "").replace("\x00", "").strip())
        page_texts.append(text if readable else "")
        has_text |= readable
        if not readable:
            # A truly blank page does not make a text document hybrid.
            has_scan |= bool(page.get_bboxlog())
            continue

        # Image bounding boxes use unrotated coordinates, including on rotated pages.
        bounds = page.rect * page.derotation_matrix
        has_scan |= sum(
            (pymupdf.Rect(image["bbox"]) & bounds).get_area()
            for image in page.get_image_info()
        ) >= bounds.get_area() * SCAN_IMAGE_COVERAGE

    if has_text and has_scan:
        return "hybrid", page_texts
    return ("vector" if has_text else "image"), page_texts


def process_pdf(source, output_dir, language, tessdata):
    with pymupdf.open(source) as document:
        if not document.is_pdf or document.needs_pass or not len(document):
            raise ValueError("페이지를 읽을 수 있는 PDF가 아닙니다.")

        pdf_type, page_texts = classify_pdf(document)
        if pdf_type == "hybrid":
            from hybrid_layout import parse_hybrid_page

            pages = []
            for page in document:
                try:
                    content = parse_hybrid_page(page, language, tessdata)
                except (OSError, RuntimeError) as error:
                    raise RuntimeError(f"{page.number + 1}쪽 처리 실패: {error}") from error
                text = "\n".join(item["text"] for item in content if item["type"] == "text")
                pages.append({"page_number": page.number + 1, "text": text, "content": content})
                if len(pages) % 50 == 0:
                    print(f"{source.name}: {len(pages)}/{len(document)}쪽 처리", flush=True)
        elif pdf_type == "image":
            for page in document:
                if page.get_bboxlog():
                    for dpi in (300, 200):
                        ocr_page = page.get_textpage_ocr(
                            language=language, dpi=dpi, full=True, tessdata=tessdata
                        )
                        text = page.get_text("text", textpage=ocr_page)
                        if text.strip():
                            page_texts[page.number] = text
                            break

    if pdf_type != "hybrid":
        pages = [
            {"page_number": number, "text": text}
            for number, text in enumerate(page_texts, start=1)
        ]
    methods = {"image": "ocr", "vector": "embedded_text", "hybrid": "mixed"}

    result = {
        "source_file": source.name,
        "pdf_type": pdf_type,
        "extraction_method": methods[pdf_type],
        "pages": pages,
    }
    destination = output_dir / f"{source.stem}.json"
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output_dir, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
        try:
            json.dump(result, temporary, ensure_ascii=False, indent=2)
            temporary.write("\n")
            temporary.close()
            temporary_path.replace(destination)
        finally:
            temporary_path.unlink(missing_ok=True)
    print(f"{source.name} → {pdf_type}: {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ocr-lang", default="eng", help="OCR 언어 (예: kor+eng)")
    parser.add_argument("--tessdata", help=".traineddata 파일이 있는 폴더")
    args = parser.parse_args()

    input_dir = DATA_DIR / "input"
    output_dir = DATA_DIR / "output"
    hybrid_dir = DATA_DIR / "hybrid"
    for directory in (input_dir, output_dir, hybrid_dir):
        directory.mkdir(parents=True, exist_ok=True)

    sources = sorted(
        path for directory in (input_dir, hybrid_dir) for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() == ".pdf"
    )
    if not sources:
        print(f"입력 PDF가 없습니다. {input_dir}에 PDF를 넣어 주세요.")

    exit_code = 0
    output_stems = Counter(path.stem for path in sources)
    for source in sources:
        try:
            destination_dir = output_dir
            if output_stems[source.stem] > 1:
                destination_dir = output_dir / source.parent.name
                destination_dir.mkdir(exist_ok=True)
            process_pdf(source, destination_dir, args.ocr_lang, args.tessdata)
        except (OSError, ValueError, RuntimeError, ImportError) as error:
            print(f"{source.name}: {error}", file=sys.stderr)
            exit_code = 1
    return exit_code


def pdf_pages(path):
    from common.runtime import sha256

    digest=sha256(path);records=[]
    with pymupdf.open(path) as doc:
        if doc.needs_pass:raise ValueError('암호화 PDF: 권한 확인 필요')
        for page in doc:
            # TODO 20261222-B-02-01 · 페이지별 본문 추출하기 [필수]
            # [입력] doc 안을 순회 중이며 page는 현재 한 쪽입니다. 뒤쪽에서 이 페이지의 기록을
            #    만듭니다.
            # [할 일] PyMuPDF의 페이지 텍스트 추출 기능으로 일반 문자열을 얻으세요. 위치 기반 정렬을 켜고
            #    결과를 text에 담아 페이지 구분을 유지하세요.
            # [확인] pdf_pages.jsonl 첫 줄의 text를 원문과 대조하고
            #    reading_order.json에서 정렬 전후의 차이를 살펴보세요.
            raise NotImplementedError("20261222-B-02-01: TODO 완성 후 다시 실행")
            # END TODO 20261222-B-02-01
            # TODO 20261222-B-02-02 · 독자 기준 쪽 번호 만들기 [필수]
            # [입력] page의 내부 번호는 첫 쪽이 0입니다. 보고서의 page_number는 첫 쪽이
            #    1입니다.
            # [할 일] 현재 페이지의 내부 번호를 독자 기준 정수 number로 변환하세요. 페이지 객체 자체는
            #    바꾸지 마세요.
            # [확인] 공통 PDF의 첫 레코드와 마지막 레코드에 기록된 쪽 번호가 1과 58인지 확인하세요.
            raise NotImplementedError("20261222-B-02-02: TODO 완성 후 다시 실행")
            # END TODO 20261222-B-02-02
            records.append({'document_id':digest,'source_file':Path(path).name,'source_sha256':digest,'page_number':number,'content_type':'page_text','parser':'PyMuPDF','parser_version':pymupdf.__version__,'text':text,'status':'review_required' if text.strip() else 'ocr_review_required'})
    if not records:raise ValueError('PDF 페이지 없음')
    return records

def pdf_blocks(path,page_number):
    with pymupdf.open(path) as doc:
        if not 1<=page_number<=len(doc):raise ValueError('페이지 범위 오류')
        # 제공 코드: 텍스트 Block(type=0)만 선택하고 좌표와 text를 저장합니다.
        blocks=[{'block_index':int(b[5]),'bbox':[round(x,2) for x in b[:4]],'text':b[4]} for b in doc[page_number-1].get_text('blocks') if b[6]==0]
    return blocks

def version_table(path):
    from common.runtime import BIBER_HASH, sha256

    if sha256(path)!=BIBER_HASH:raise ValueError('이 좌표 규칙은 제공 Biber 원천 전용')
    with pymupdf.open(path) as doc:
        words=doc[4].get_text('words',clip=pymupdf.Rect(250,100,401,615));groups={}
        for w in words:
            # 제공 코드: y 좌표를 소수 첫째 자리로 묶고 x=320 경계로 열을 나눕니다.
            y=round(w[1],1)
            groups.setdefault(y,[[],[]])[int(w[0]>=320)].append((w[0],w[4]))
        rows=[[' '.join(t for _,t in sorted(cell)) for cell in groups[y]] for y in sorted(groups)]
        if not rows or rows[0]!=['Biber version','Biblatex version'] or any(not all(r) for r in rows):raise ValueError('Biber 표 구조 불일치')
        return rows

def draw_blocks(path,page_number,blocks,out):
    import numpy as np
    from common.plotting import plt, save_plot
    from matplotlib.patches import Rectangle

    with pymupdf.open(path) as doc:
        page=doc[page_number-1];pix=page.get_pixmap(matrix=pymupdf.Matrix(1.3,1.3),colorspace=pymupdf.csRGB,alpha=False)
        a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)
        fig,ax=plt.subplots(figsize=(6,6.6));ax.imshow(a,extent=(0,page.rect.width,page.rect.height,0))
        for b in blocks:
            x0,y0,x1,y1=b['bbox'];ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,linewidth=1,color='tab:orange'))
        ax.set(title=f'Text blocks | page {page_number}',xlabel='x (pt)',ylabel='y (pt)');save_plot(fig,out)

def run(ctx,out,previous):
    from common.plotting import plt, save_plot
    from common.runtime import BIBER_HASH, sources_of, write_csv, write_json, write_jsonl

    records=[];blocks=[];tables=[];order=[];repeat=[]
    for s in sources_of(ctx,'pdf'):
        p=s['path'];rec=pdf_pages(p);records.extend(rec)
        number=min(5,len(rec));b=pdf_blocks(p,number);blocks.extend([dict(x,source_file=p.name,source_sha256=s['sha256'],page_number=number) for x in b]);draw_blocks(p,number,b,out/'figures'/f'{s["id"]}_blocks.png')
        if s['sha256']==BIBER_HASH:tables=version_table(p)
        with pymupdf.open(p) as doc:
            page=doc[number-1];order.append({'file':p.name,'page':number,'stored':page.get_text('text'),'sort_true':rec[number-1]['text'],'note':'좌표 정렬은 논리적 읽기 순서를 보장하지 않음'})
            counts=Counter()
            for page in doc:
                candidates=set()
                for block in page.get_text('blocks'):
                    if block[6]==0 and (block[1]<page.rect.height*.10 or block[3]>page.rect.height*.90):
                        t=' '.join(block[4].split());
                        if t:candidates.add(t)
                counts.update(candidates)
            repeat.extend({'file':p.name,'text':k,'pages':v,'status':'candidate_only'} for k,v in counts.items() if v>=3)
    # TODO 20261222-B-02-03 · 페이지 기록을 JSONL로 저장하기 [필수]
    # [입력] records에는 처리한 PDF의 페이지별 사전이 순서대로 들어 있습니다. out은 이번
    #    실행 폴더입니다.
    # [할 일] 공통 JSONL 저장 함수에 출력 경로와 records를 전달해 out 아래
    #    pdf_pages.jsonl을 만드세요. 한 줄에는 한 페이지의 사전이 들어가야 합니다.
    # [확인] 공통 PDF의 파일이 58줄이며 각 줄을 따로 JSON으로 읽을 수 있는지 확인하세요.
    raise NotImplementedError("20261222-B-02-03: TODO 완성 후 다시 실행")
    # END TODO 20261222-B-02-03
    write_json(out/'text_blocks.json',blocks);write_json(out/'reading_order.json',order);write_json(out/'header_footer_candidates.json',repeat)
    write_csv(out/'extracted_tables.csv',tables[0] if tables else ['Biber version','Biblatex version'],tables[1:] if tables else [])
    if records:
        fig,ax=plt.subplots(figsize=(10,3.5));ax.bar(range(1,len(records)+1),[len(r['text']) for r in records]);ax.set(xlabel='Page record index',ylabel='Extracted characters',title='PDF extracted text length');save_plot(fig,out/'figures/page_lengths.png')
    return {'pdf_pages':len(records),'table_rows':max(0,len(tables)-1),'empty_pages':sum(not r['text'].strip() for r in records),'table_rule':'Biber hash only','review':'reading order/meaning not approved'}


if __name__ == "__main__":
    raise SystemExit(main())
