"""선택 시연 (14~16p) · 실제 샘플의 파일→수치→표현 확인. 원천 변경 없음."""

# VS Code에서 이 파일을 직접 실행해도 난이도 공통 모듈을 찾습니다.
import sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) in sys.path:
    sys.path.remove(str(_ROOT))
sys.path.insert(0, str(_ROOT))
import argparse, gzip
import numpy as np
from common.support import sample, EXPLORE_OUTPUT as OUTPUT, run_folder


def main():
    p = argparse.ArgumentParser()
    p.add_argument("format", choices=["eeg", "mri", "dicom", "excel", "pdf", "video"])
    a = p.parse_args()
    folder = run_folder(OUTPUT, "view_")
    if a.format == "eeg":
        from matplotlib import pyplot as plt

        src, _ = sample("eeg")
        x = np.fromfile(src, dtype="<f8").reshape(-1, 4)
        t = np.arange(len(x)) / 80.0
        print("shape", x.shape, "first row", x[0])
        print("공식 예제 10초 시간축; 실제 단위 미확인")
        fig, ax = plt.subplots()
        ax.plot(t, x[:, 0])
        ax.set(
            xlabel="Example time (s)",
            ylabel="Stored sample value (unit unknown)",
            title="Matplotlib EEG channel 1",
        )
        fig.savefig(folder / "eeg.png")
        plt.close(fig)
    elif a.format == "mri":
        from matplotlib import pyplot as plt

        src, _ = sample("mri")
        x = np.frombuffer(gzip.decompress(src.read_bytes()), dtype="<u2").reshape(256, 256)
        print(x.shape, x.dtype, x[128, 128])
        plt.imsave(folder / "mri.png", x, cmap="gray")
    elif a.format == "dicom":
        import pydicom
        from matplotlib import pyplot as plt

        src, _ = sample("dicom")
        ds = pydicom.dcmread(src)
        x = ds.pixel_array
        print(
            "Educational SC (not clinical CT)",
            ds.Modality,
            ds.Rows,
            ds.Columns,
            ds.BitsAllocated,
            x[128, 128],
        )
        plt.imsave(folder / "dicom.png", x, cmap="gray")
    elif a.format == "excel":
        import pandas as pd

        src, _ = sample("xlsx")
        book = pd.ExcelFile(src)
        print(book.sheet_names)
        print(book.parse(book.sheet_names[0]).head().to_string(index=False))
    elif a.format == "pdf":
        import fitz

        src, _ = sample("pdf")
        with fitz.open(src) as doc:
            print("pages", len(doc), "first text", doc[0].get_text()[:500])
            doc[0].get_pixmap().save(folder / "pdf_page1.png")
    else:
        import cv2

        src, _ = sample("video")
        cap = cv2.VideoCapture(str(src))
        print("시연 영상: 촬영 원본 및 권리 미검증; 외부 공개/학습 제외")
        print("FPS", cap.get(cv2.CAP_PROP_FPS), "frames", cap.get(cv2.CAP_PROP_FRAME_COUNT))
        ok, frame = cap.read()
        cap.release()
        if not ok:
            raise ValueError("Unable to decode video")
        cv2.imwrite(str(folder / "frame.png"), frame)
    print("출력 폴더:", folder)


if __name__ == "__main__":
    main()
