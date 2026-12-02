"""E1: chay 6 ca B6 qua DUNG loi san pham (app.analyzer.analyze_code - cung duong voi web va CLI) va cham voi dap an doc lap.

Cach chay (thu muc goc repo, da bat .venv, .env co GROQ_API_KEY):
    python -m b5_b6.run_e1 --runs 3
Ket qua: b5_b6/results_e1/ket_qua_e1.md va <ca>_lan<n>.json
"""
import argparse
import json
import time
from pathlib import Path

from dotenv import load_dotenv

from app.analyzer import AnalysisError, analyze_code
from b5_b6.run_b5 import check_report, grade, mask_secrets

HERE = Path(__file__).resolve().parent


def _cause(ex):
    """Nguyen nhan goc (loai loi, ma HTTP) de phan biet gioi han luot goi, qua thoi gian hay loi khac."""
    c = ex.__cause__
    return f" [goc: {type(c).__name__}, HTTP {getattr(c, 'status_code', None)}]" if c else ""


def run(runs, cases, client=None, out_dir=None, pause=3.0):
    answers = json.loads((HERE / "answers.json").read_text(encoding="utf-8"))
    out = out_dir or (HERE / "results_e1")
    out.mkdir(exist_ok=True)
    rows = []
    for cid in cases:
        code = (HERE / "cases" / f"{cid}.py").read_text(encoding="utf-8")
        for n in range(1, runs + 1):
            rec = {"ca": cid, "lan": n}
            t0 = time.time()
            try:
                report = analyze_code(f"{cid}.py", code, language="Python", source="e1", client=client)
                rec["giay"] = round(time.time() - t0, 1)
                (out / f"{cid}_lan{n}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
                ai_part = {k: report[k] for k in ("analysis_type", "summary", "findings", "limitations")}
                for f in ai_part["findings"]:
                    f["location"] = {"start_line": f["location"]["start_line"], "end_line": f["location"]["end_line"]}
                _, warns = check_report(ai_part, mask_secrets(code))
                passed, note = grade(cid, ai_part, warns, answers[cid])
                rec.update(ket_qua="ĐẠT" if passed else "CHƯA ĐẠT", ghi_chu=note,
                           nhan_dinh=", ".join(f"{f['rule']}({f['confidence']}, dòng {f['location']['start_line']}-{f['location']['end_line']})"
                                               for f in ai_part["findings"]) or "[]")
            except AnalysisError as ex:  # loi san pham tra ve cho nguoi dung: 429, JSON sai, trich dan sai...
                rec.update(giay=round(time.time() - t0, 1), ket_qua="CHƯA ĐẠT", ghi_chu=f"Web sẽ báo lỗi {ex.code}: {ex}" + _cause(ex), nhan_dinh="-")
            rows.append(rec)
            print(f"{cid} lần {n}: {rec['ket_qua']} – {rec['ghi_chu'][:110]}", flush=True)
            if pause:
                time.sleep(pause)
    ok = sum(r["ket_qua"] == "ĐẠT" for r in rows)
    md = ["# E1 – 6 ca B6 qua lõi sản phẩm (app/analyzer.py)", "",
          f"Cùng đường xử lý với web và CLI: che bí mật → gọi Groq → kiểm tra hợp đồng B4 → thử lại tối đa 1 lần. "
          f"{runs} lần mỗi ca · {time.strftime('%d/%m/%Y %H:%M')}", "",
          f"**Đạt {ok}/{len(rows)} lượt.** Đáp án: b5_b6/answers.json (đã kiểm chứng bằng verify_ground_truth.py).", "",
          "| Ca | Lần | Kết quả | Nhận định AI | Ghi chú | Giây |", "|---|---|---|---|---|---|"]
    md += [f"| {r['ca']} | {r['lan']} | {r['ket_qua']} | {r['nhan_dinh']} | {r['ghi_chu'].replace('|', '/')} | {r['giay']} |" for r in rows]
    (out / "ket_qua_e1.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nĐạt {ok}/{len(rows)} lượt. Bảng kết quả: {out / 'ket_qua_e1.md'}")
    return ok, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--cases", nargs="*")
    args = ap.parse_args()
    load_dotenv(HERE.parent / ".env")
    cases = args.cases or sorted(p.stem for p in (HERE / "cases").glob("case_*.py"))
    run(args.runs, cases)


if __name__ == "__main__":
    main()
