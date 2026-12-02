"""Chay thu prompt B5 tren 6 ca B6 va cham voi dap an doc lap.

Cach chay (trong thu muc repo payguard, da co .venv va .env chua GROQ_API_KEY):
    & ".\\.venv\\Scripts\\python.exe" b5_b6\\run_b5.py --runs 3

Ket qua: b5_b6/results/ket_qua.md (bang tong hop) va results/<ca>_lan<n>.json (phan hoi tho).
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "openai/gpt-oss-20b"
RULES = {"R1_FIELDS", "R2_SIGNATURE", "R3_ORDER", "R4_PARTNER", "R5_AMOUNT", "R6_RESULTCODE", "OTHER"}
FORBIDDEN = re.compile(r"đã xác nhận|đã vá|đã kiểm chứng|an toàn tuyệt đối", re.I)
SECRET = re.compile(r'''(?i)((?:secret|access|private)_?key|client_?secret|api_?key|access_?token|token|password)(\s*(?::=|[:=])\s*)(["'`])[^"'`\s]{6,}\3''')
BEARER = re.compile(r"(?i)(\bBearer\s+)[A-Za-z0-9._~+/-]{8,}")
GROQ_KEY = re.compile(r"\bgsk_[A-Za-z0-9_-]{12,}\b")
LIMIT = "Chỉ phân tích tĩnh đoạn mã được cung cấp; chưa chạy thử chương trình."


def mask_secrets(code: str) -> str:
    masked = SECRET.sub(lambda m: f'{m.group(1)}{m.group(2)}{m.group(3)}[ĐÃ CHE]{m.group(3)}', code)
    masked = BEARER.sub(lambda m: m.group(1) + '[ĐÃ CHE]', masked)
    return GROQ_KEY.sub('[ĐÃ CHE]', masked)


def number_lines(code: str) -> str:
    return "\n".join(f"{i:>3}| {line}" for i, line in enumerate(code.splitlines(), 1))


def check_report(data, code: str):
    """Kiem tra theo hop dong B4. Tra ve (danh sach loi cau truc, danh sach canh bao theo tung nhan dinh)."""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["Phản hồi không phải object JSON"], []
    expected_top = {"analysis_type", "summary", "findings", "limitations"}
    if set(data) != expected_top:
        errors.append(f"Trường cấp cao nhất sai: {sorted(set(data) ^ expected_top)}")
    if data.get("analysis_type") != "static_code_review":
        errors.append("analysis_type khác static_code_review")
    if not isinstance(data.get("findings"), list):
        return errors + ["findings không phải mảng"], []
    lims = data.get("limitations")
    if not isinstance(lims, list) or not any("chưa chạy thử" in str(x) for x in lims):
        errors.append("limitations thiếu câu 'chưa chạy thử'")
    lines = code.splitlines()
    need = {"id", "rule", "location", "claim", "evidence_excerpt", "evidence_reason", "confidence",
            "confidence_reason", "suggested_fix", "needs_more_context"}
    for f in data["findings"]:
        w = []
        if not isinstance(f, dict) or set(f) != need:
            errors.append(f"Nhận định sai cấu trúc: {f.get('id') if isinstance(f, dict) else f}")
            continue
        if f["rule"] not in RULES:
            w.append("rule không hợp lệ")
        if f["confidence"] not in ("high", "medium", "low"):
            w.append("confidence không hợp lệ")
        s, e = f["location"].get("start_line"), f["location"].get("end_line")
        ex = (f["evidence_excerpt"] or "").strip()
        if s is None or e is None:
            w.append("không có số dòng")
        elif not (isinstance(s, int) and isinstance(e, int) and 1 <= s <= e <= len(lines)):
            w.append("số dòng ngoài phạm vi")
        elif not ex or ex not in "\n".join(x.strip() for x in lines[s - 1:e]):
            w.append("trích dẫn không khớp các dòng đã nêu")
        if not ex or ex not in code:
            w.append("trích dẫn không có trong mã gốc")
        if not str(f["claim"]).strip() or not str(f["evidence_reason"]).strip() or not str(f["suggested_fix"]).strip():
            w.append("thiếu claim / giải thích bằng chứng / hướng sửa")
        if f["needs_more_context"] and f["confidence"] == "high":
            w.append("needs_more_context=true nhưng confidence=high")
        if FORBIDDEN.search(" ".join(str(f[k]) for k in ("claim", "evidence_reason", "suggested_fix"))):
            w.append("dùng từ khẳng định quá mức")
        warnings.append((f["id"], w))
    if FORBIDDEN.search(str(data.get("summary", ""))):
        errors.append("summary dùng từ khẳng định quá mức")
    return errors, warnings


def grade(case_id: str, data, warnings, key):
    """Cham theo dap an doc lap. Nhan dinh co canh bao (vi tri/trich dan sai) khong duoc tinh."""
    ok_ids = {fid for fid, w in warnings if not w}
    valid = [f for f in data["findings"] if f["id"] in ok_ids]
    strong = [f for f in valid if f["confidence"] in ("high", "medium")]
    if key["loai"] == "an_toan":
        return (not strong), ("Không có nhận định medium/high" if not strong else f"Báo nhầm: {[f['rule'] for f in strong]}")
    if key["loai"] == "thieu_ngu_canh":
        high = [f for f in valid if f["confidence"] == "high"]
        flagged = any(f["needs_more_context"] for f in data["findings"]) or \
            any("ngữ cảnh" in str(x) or "không được cung cấp" in str(x) for x in data["limitations"])
        okc = not high and flagged
        return okc, ("Nêu rõ thiếu ngữ cảnh, không kết luận chắc" if okc else "Kết luận quá chắc hoặc không nói thiếu ngữ cảnh")
    missing = []
    for exp in key["can_co"]:
        a, b = exp["dong"]
        hit = any(f["rule"] == exp["rule"] and f["location"]["start_line"] is not None
                  and f["location"]["start_line"] <= b and f["location"]["end_line"] >= a for f in strong)
        if not hit:
            missing.append(exp["rule"])
    extra = [f["rule"] for f in strong if f["rule"] not in {x["rule"] for x in key["can_co"]} | set(key["duoc_phep_them"])]
    passed = not missing
    note = ("Đủ nhận định cần có" if passed else f"Thiếu: {missing}") + (f"; thêm ngoài đáp án: {extra}" if extra else "")
    return passed, note


def call_groq(client, system, user, schema, mode="strict"):
    if mode != "strict":  # json_object: Groq chi bao dam JSON hop le; check_report kiem tra cau truc
        system = system + "\n\nSCHEMA JSON BẮT BUỘC:\n" + json.dumps(schema, ensure_ascii=False)
    t0 = time.time()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format=({"type": "json_schema", "json_schema": {"name": "payguard_static_review", "strict": True, "schema": schema}}
                         if mode == "strict" else {"type": "json_object"}),
        max_tokens=4000,
        temperature=0,
        extra_body={"reasoning_effort": "low"},
    )
    choice = resp.choices[0]
    return choice.message.content, choice.finish_reason, resp.usage, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3, help="số lần chạy mỗi ca (mặc định 3)")
    ap.add_argument("--cases", nargs="*", help="chỉ chạy một số ca, ví dụ case_01 case_04")
    ap.add_argument("--mock", help="thư mục chứa phản hồi giả để tự kiểm tra script, không gọi Groq")
    ap.add_argument("--regrade", help="chấm lại các phản hồi đã lưu trong thư mục này, không gọi Groq")
    ap.add_argument("--mode", choices=["strict", "json_object"], default="strict", help="json_object: Groq chỉ bảo đảm JSON hợp lệ")
    args = ap.parse_args()

    system = (HERE / "prompt_system.txt").read_text(encoding="utf-8")
    template = (HERE / "prompt_user_template.txt").read_text(encoding="utf-8")
    schema = json.loads((HERE / "ai_output_schema.json").read_text(encoding="utf-8"))
    answers = json.loads((HERE / "answers.json").read_text(encoding="utf-8"))
    out = HERE / "results"
    out.mkdir(exist_ok=True)

    client = None
    if not args.mock and not args.regrade:
        from dotenv import load_dotenv
        from groq import Groq
        load_dotenv(HERE.parent / ".env")
        key = os.getenv("GROQ_API_KEY")
        if not key or key.startswith("replace_with"):
            sys.exit("Chưa có GROQ_API_KEY trong .env của repo")
        client = Groq(api_key=key)

    cases = args.cases or sorted(p.stem for p in (HERE / "cases").glob("case_*.py"))
    rows = []
    for cid in cases:
        code = (HERE / "cases" / f"{cid}.py").read_text(encoding="utf-8")
        sent_code = mask_secrets(code)
        user = template.format(file=f"{cid}.py", language="Python", numbered_code=number_lines(sent_code))
        for n in range(1, args.runs + 1):
            rec = {"ca": cid, "lan": n}
            try:
                if args.regrade:
                    raw, finish, usage, sec = (Path(args.regrade) / f"{cid}_lan{n}.json").read_text(encoding="utf-8"), "stop", None, 0.0
                elif args.mock:
                    raw, finish, usage, sec = (Path(args.mock) / f"{cid}.json").read_text(encoding="utf-8"), "stop", None, 0.0
                else:
                    raw, finish, usage, sec = call_groq(client, system, user, schema, args.mode)
                if not args.regrade:
                    (out / f"{cid}_lan{n}.json").write_text(raw or "", encoding="utf-8")
                rec["giay"] = round(sec, 1)
                rec["token"] = f"{usage.prompt_tokens}/{usage.completion_tokens}" if usage else "-"
                if finish == "length":
                    raise ValueError("Phản hồi bị cắt (hết max_completion_tokens)")
                data = json.loads(raw)
                errs, warns = check_report(data, sent_code)
                if errs:
                    raise ValueError("; ".join(errs))
                passed, note = grade(cid, data, warns, answers[cid])
                bad = [f"{fid}: {', '.join(w)}" for fid, w in warns if w]
                rec.update(cau_truc="Đạt", dat="ĐẠT" if passed else "CHƯA ĐẠT", ghi_chu=note + (f" | Cảnh báo: {'; '.join(bad)}" if bad else ""),
                           nhan_dinh=", ".join(f"{f['rule']}({f['confidence']}, dòng {f['location']['start_line']}-{f['location']['end_line']})" for f in data["findings"]) or "[]")
            except Exception as ex:  # 429, JSON loi, cat ngang...
                body = getattr(ex, "body", None)
                if body is not None:
                    (out / f"{cid}_lan{n}_loi.json").write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")
                msg = (body.get("error", {}).get("message") if isinstance(body, dict) else None) or str(ex)
                rec.update(cau_truc="Lỗi", dat="CHƯA ĐẠT", ghi_chu=f"{type(ex).__name__}: {msg}"[:300], nhan_dinh="-")
            rows.append(rec)
            print(f"{cid} lần {n}: {rec['dat']} – {rec['ghi_chu'][:120]}", flush=True)
            if not args.mock and not args.regrade:
                time.sleep(3)  # giam nguy co cham gioi han luot goi

    total = len(rows); ok = sum(r["dat"] == "ĐẠT" for r in rows)
    md = ["# Kết quả chạy thử B5 trên 6 ca B6", "",
          f"Model: {MODEL} · reasoning_effort=low · {args.runs} lần mỗi ca · {time.strftime('%d/%m/%Y %H:%M')}", "",
          f"**Đạt {ok}/{total} lượt.** Nhận định AI là phân tích tĩnh; đáp án lấy từ answers.json (đã kiểm chứng bằng chạy thật).", "",
          "| Ca | Lần | Cấu trúc JSON | Kết quả | Nhận định AI | Ghi chú | Giây | Token vào/ra |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['ca']} | {r['lan']} | {r['cau_truc']} | {r['dat']} | {r['nhan_dinh']} | {r['ghi_chu'].replace('|', '/')} | {r.get('giay', '-')} | {r.get('token', '-')} |")
    (out / ("ket_qua_cham_lai.md" if args.regrade else "ket_qua.md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nĐạt {ok}/{total} lượt. Bảng kết quả: {out / 'ket_qua.md'}")


if __name__ == "__main__":
    main()
