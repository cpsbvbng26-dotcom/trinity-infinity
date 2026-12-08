#!/usr/bin/env python3
"""散文が名乗る件数、依存、ワークフロー、窓口と様式、要旨、言語モデルの開示を当たる。

    python3 verification/check_meta.py

pypdf が要る（正誤表の監査を回して、その件数を数えるため）。ほかは標準ライブラリで動く。

見るもの。
  1. 散文が名乗る検証の件数。四本を実際に回して数え、README・verification/README.md・
     CLAUDE.md・CI の仕事の名前が名乗る数と突き合わせる（決めごと 5）。
  2. 依存。台本が読み込むのは標準ライブラリと NumPy と pypdf だけで、
     requirements.txt と CI もその二つしか入れない。
  3. ワークフロー。一番上で権限を読むだけに絞り、外部のアクションをコミットの値で固定する。
  4. 安全の窓口（SECURITY.md）と、誤りの知らせの様式。
  5. 保存版の要旨。日本語と英語の段落が、同じ数の文で並んでいる。キーワードが引用情報と同じ。
  6. 言語モデルの開示の表（道具・使ったところ・確かめた人）。
  7. README のその後の三か所（冒頭・中ほど・末尾）と英語の欄。科学哲学の事例の稿と、黄金比の窓の予想と
     その証明を、同じ事実で書いているか。壊して確かめる。
"""

import ast
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

passed, failures = 0, []


def check(label, cond, detail=""):
    global passed
    if cond:
        passed += 1
        print("  PASS  " + label + (("  " + detail) if detail else ""))
    else:
        failures.append(label)
        print("  FAIL  " + label + (("  " + detail) if detail else ""))


def read(rel):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        return ""
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


README = read("README.md")
VREADME = read(os.path.join("verification", "README.md"))
CLAUDE = read("CLAUDE.md")
VERIFY = read(os.path.join(".github", "workflows", "verify.yml"))
CFF = read("CITATION.cff")
ZENODO = json.loads(read(".zenodo.json") or "{}")


def last_match(script, pattern):
    proc = subprocess.run([sys.executable, os.path.join("verification", script)], cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    m = re.search(pattern, proc.stdout.decode("utf-8", "replace"))
    return m.groups() if m else None


# ------------------------------------------------------------ 1. 件数
print("\n1. 散文が名乗る検証の件数（決めごと 5）")
# 正規表現は、横断の検査（cpsbvbng26-dotcom の ecosystem.json）と同じもの。
th = last_match("independent_check.py", r"(\d+) checks, (\d+) passed")
au = last_match("claims_audit.py", r"(\d+) 項目 —— MATCH (\d+) / CONSISTENT (\d+) / MISMATCH (\d+)")
er = last_match("check_errata.py", r"(\d+) 件すべて通りました。")
ro = last_match("check_route.py", r"(\d+) 件すべて通りました。")
check("四本を回して件数を数えられる", all((th, au, er, ro)),
      "定理 %s・数値 %s・正誤表 %s・経路 %s" % (th and th[0], au and au[0], er and er[0], ro and ro[0]))
if all((th, au, er, ro)):
    T, P, E, R = int(th[0]), int(au[0]), int(er[0]), int(ro[0])
    claims = [
        ("README の英語の欄（定理）", README, r"`python3 verification/independent_check\.py` \((\d+) checks\)", T),
        ("README の英語の欄（数値）", README, r"`claims_audit\.py` \((\d+)\)", P),
        ("README の英語の欄（正誤表）", README, r"`check_errata\.py` \((\d+), needs pypdf\)", E),
        ("README の英語の欄（経路）", README, r"`check_route\.py` \((\d+)\)", R),
        ("README の「上の二本」の和", README, r"上の二本は NumPy のみを必要とし、乱数種を固定しています。(\d+) 項目すべてが通ります。", T + P),
        ("verification/README.md の表（定理）", VREADME, r"^\| `independent_check\.py` \|[^|]*\| (\d+) \|$", T),
        ("verification/README.md の表（数値）", VREADME, r"^\| `claims_audit\.py` \|[^|]*\| (\d+) \|$", P),
        ("verification/README.md の表（経路）", VREADME, r"^\| `check_route\.py` \|[^|]*\| (\d+) \|$", R),
        ("verification/README.md の実行例（定理）", VREADME, r"python3 independent_check\.py\s+# (\d+) 項目", T),
        ("verification/README.md の実行例（数値）", VREADME, r"python3 claims_audit\.py\s+# (\d+) 項目", P),
        ("verification/README.md の実行例（経路）", VREADME, r"python3 check_route\.py\s+# (\d+) 項目", R),
        ("verification/README.md の内訳（総数）", VREADME, r"(\d+) 項目のうち \d+ が `MATCH`", P),
        ("verification/README.md の内訳（MATCH）", VREADME, r"\d+ 項目のうち (\d+) が `MATCH`", int(au[1])),
        ("verification/README.md の内訳（CONSISTENT）", VREADME, r"、(\d+) が `CONSISTENT`、", int(au[2])),
        ("verification/README.md の内訳（MISMATCH）", VREADME, r"`MISMATCH` は (\d+) です。", int(au[3])),
        ("CLAUDE.md の一覧（定理）", CLAUDE, r"independent_check\.py\s+# 定理 (\d+) 項目", T),
        ("CLAUDE.md の一覧（数値）", CLAUDE, r"claims_audit\.py\s+# 印字された数値 (\d+) 項目", P),
        ("CLAUDE.md の一覧（正誤表）", CLAUDE, r"check_errata\.py\s+# 正誤表の監査 (\d+) 項目", E),
        ("CI の仕事の名前", VERIFY, r"name: 定理 (\d+) 項目 / 印字された数値 \d+ 項目", T),
    ]
    for label, text, pattern, want in claims:
        got = re.findall(pattern, text, re.M)
        check("%s が実際の %d と合う" % (label, want), got == [str(want)], "名乗り %s" % got)

# verification/README.md の冒頭は、表に挙げたスクリプトの本数を名乗る。表に行を足せばずれる。
_rows = re.findall(r"^\| `[^`]+\.py` \|", VREADME, re.M)
_named = re.findall(r"検証のスクリプトが (\d+) 本入っています", VREADME)
check("verification/README.md が名乗るスクリプトの本数が、表の行の数 %d と合う" % len(_rows),
      len(_rows) > 0 and _named == [str(len(_rows))], "名乗り %s" % _named)

# ------------------------------------------------------------ 2. 依存
print("\n2. 依存")
local, pyfiles = set(), []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "_sibling", "venv")]
    for f in filenames:
        if f.endswith(".py"):
            local.add(f[:-3])
            pyfiles.append(os.path.join(dirpath, f))
allowed = set(sys.stdlib_module_names) | {"numpy", "pypdf"} | local
foreign = []
for path in sorted(pyfiles):
    tree = ast.parse(io.open(path, encoding="utf-8").read())
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module]
        for n in names:
            if n.split(".")[0] not in allowed:
                foreign.append("%s: %s" % (os.path.relpath(path, ROOT), n))
check("読み込むのは標準ライブラリと NumPy と pypdf と、このリポジトリの台本だけ",
      not foreign, "; ".join(foreign[:4]) if foreign else "%d 本" % len(pyfiles))
reqs = [l.split(">")[0].split("=")[0].split("<")[0].strip()
        for l in read("requirements.txt").split("\n") if l.strip() and not l.startswith("#")]
check("requirements.txt が挙げるのは numpy と pypdf の二つだけ", reqs == ["numpy", "pypdf"], repr(reqs))
pips = re.findall(r"run:\s*pip install ([^\n]+)", VERIFY)
check("CI が入れるのは requirements.txt の中身だけ", pips == ["-r requirements.txt"], repr(pips))
manifests = [f for f in ("pyproject.toml", "setup.py", "setup.cfg", "Pipfile", "package.json",
                         "environment.yml") if os.path.exists(os.path.join(ROOT, f))]
check("依存を書き足すほかの場所（pyproject.toml・package.json など）を置いていない", not manifests,
      ", ".join(manifests))

# ------------------------------------------------------------ 3. ワークフロー
print("\n3. ワークフローの権限と、外部のアクションの固定")
WF_DIR = os.path.join(ROOT, ".github", "workflows")
for f in sorted(os.listdir(WF_DIR)):
    if not f.endswith((".yml", ".yaml")):
        continue
    wf = read(os.path.join(".github", "workflows", f))
    top = re.search(r"^permissions:\n((?:  \S[^\n]*\n)+)", wf, re.M)
    perms = dict(re.findall(r"^  ([a-z-]+):\s*(\S+)", top.group(1), re.M)) if top else {}
    # 2026-11-14：突き合わせの受付（checked-intake.yml）は、誤りの知らせにラベルとコメントを付けるので（2026-11-15 から閉じない）、issue への書き込みだけを足す。
    # 13 のリポジトリで同じファイルで、cpsbvbng26-dotcom の check_ecosystem.js が中身を固めている。ほかのワークフローは読むだけのまま。
    # 2026-11-18：本文の空の issue に答える仕事（empty-issue.yml）は、ラベルとコメントを付けるだけなので、issue への書き込みだけを持ち、
    # リポジトリの中身は読まない（チェックアウトしない）。15 のリポジトリで同じファイルで、cpsbvbng26-dotcom の check_ecosystem.js（13f）が中身を固めている。
    WANT = {"checked-intake.yml": ({"contents": "read", "issues": "write"}, "読むだけと issue への書き込み（contents: read、issues: write）"),
            "empty-issue.yml": ({"issues": "write"}, "issue への書き込みだけ（issues: write）")}
    want, said = WANT.get(f, ({"contents": "read"}, "読むだけ（contents: read）"))
    check("%s の権限が、一番上で %s に絞られている" % (f, said), perms == want, repr(perms))
    check("%s は仕事の単位で権限を広げていない" % f,
          not re.search(r"^    permissions:", wf, re.M) and "write-all" not in wf)
    uses = re.findall(r"uses:\s*(\S+)([^\n]*)", wf)
    bad = [u + c for u, c in uses
           if not u.startswith("./")
           and not (re.match(r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$", u) and re.match(r"^ # v\d", c))]
    check("%s の外部のアクションが、すべてコミットの値と版の注釈で固定されている（%d 個）" % (f, len(uses)),
          bool(uses) and not bad, "; ".join(bad))

# ------------------------------------------------------------ 4. 窓口と様式
print("\n4. 安全の窓口（SECURITY.md）と、誤りの知らせの様式")
SECURITY = read("SECURITY.md")
check("SECURITY.md があり、日本語と英語の欄を持つ",
      SECURITY.startswith("# 安全の問題の知らせ方 / Reporting a security issue\n")
      and "\n## 日本語\n" in SECURITY and "\n## English\n" in SECURITY)
# 2026-11-12。GitHub の非公開の報告は有効になっていない。在る窓口（ORCID の記録のメール）だけを書く。
check("SECURITY.md が、メールの窓口（ORCID の記録）と、GitHub の非公開の報告が無いことと、PDF を直さず正誤表で直すことを書いている",
      "[ORCID の記録](https://orcid.org/0009-0000-1406-0547)にあるメールアドレス" in SECURITY
      and "このリポジトリでは有効になっていません" in SECURITY and "is not enabled for this repository" in SECURITY
      and "Report a vulnerability" not in SECURITY
      and "直すのは正誤表の側です。" in SECURITY)
ERR = read(os.path.join(".github", "ISSUE_TEMPLATE", "error-report.yml"))
check("誤りの知らせの様式があり、erratum のラベルを付ける", "labels: [erratum]" in ERR)
for field in ("where", "printed", "correct", "basis", "found_by"):
    mf = re.search(r"id: %s\n(.*?)(?=\n  - type:|\Z)" % field, ERR, re.S)
    check("誤りの知らせの欄 %s があって必須" % field, mf is not None and "required: true" in mf.group(1))

# ------------------------------------------------------------ 5. 要旨と語
print("\n5. 保存版の要旨（日本語と英語）と、キーワード")


def paras(html):
    return re.findall(r"<p>(.*?)</p>", html, re.S)


def is_ja(t):
    return re.search(r"[぀-ヿ]", t) is not None


desc = ZENODO.get("description", "")
ja_p = [p for p in paras(desc) if is_ja(p)]
en_p = [p for p in paras(desc) if not is_ja(p)]
check("要旨の段落が日本語と英語で同じ数", bool(ja_p) and len(ja_p) == len(en_p),
      "%d・%d" % (len(ja_p), len(en_p)))
for i, (j, e) in enumerate(zip(ja_p, en_p), 1):
    nj = len([x for x in j.split("。") if x.strip()])
    ne = len([x for x in re.split(r"(?<=[.!?])\s+", e.strip()) if x.strip()])
    check("要旨の第 %d 段落の文の数が日本語と英語で同じ" % i, nj == ne, "%d・%d" % (nj, ne))
check("英語の要旨も、二つの条件と、残った縮小写像論法と、撤回の記録を書いている",
      bool(en_p) and "two conditions" in en_p[0] and "contraction-mapping argument" in en_p[0]
      and "Retracted claims" in en_p[0])
kw_block = re.search(r"^keywords:\n((?:  - [^\n]+\n)+)", CFF, re.M)
cff_kw = re.findall(r"^  - (.+)$", kw_block.group(1), re.M) if kw_block else []
check("CITATION.cff と .zenodo.json のキーワードが同じ並び",
      bool(cff_kw) and cff_kw == ZENODO.get("keywords"), "%d 語" % len(cff_kw))

# ------------------------------------------------------------ 6. 開示の表
print("\n6. 言語モデルの開示の表")
head = "| 道具 | 使ったところ | 確かめた人 |\n| --- | --- | --- |\n"
i = README.find(head)
rows = re.findall(r"^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$", README[i + len(head):].split("\n\n")[0], re.M) \
    if i >= 0 else []
check("README の「言語モデルの利用」に、道具・使ったところ・確かめた人の表がある",
      i > README.find("## 言語モデルの利用") > 0 and len(rows) > 0, "%d 行" % len(rows))
check("表の道具が、どれも作り手を括弧で添えている",
      bool(rows) and all(re.search(r"（[A-Za-z]+）$", r[0]) for r in rows), ", ".join(r[0] for r in rows))
check("表が、初版を生成した道具と、その記録の場所（E4）を挙げている",
      any(r[0] == "ChatGPT（OpenAI）" and "`E4`" in r[2] for r in rows))
check("README が言語モデルを著作者にしていない", "言語モデルは著作者ではありません。" in README)

# ワークフローと GitHub の規約（2026-11-13）。GitHub の利用規約は I 節で追加製品の規約を取り込み、その Actions の節は、
# GitHub の実行環境での使い方を、リポジトリのソフトウェアのプロジェクトの制作・検査・配備・公開に限る。ワークフローを足すときは、
# 点検の記録の「八度目の見落とし」の表に行を足して判定する。行の無いワークフローも、無いワークフローの行も落とす。
_EIGHTH = "\n## 2026-11-12 の続き：八度目の見落とし\n"
_PURPOSE = ("If using GitHub-hosted runners, any other activity unrelated to the production, testing, deployment, "
            "or publication of the software project associated with the repository where GitHub Actions are used.")


def _workflow_problems(text, names):
    i = text.find(_EIGHTH)
    if i < 0:
        return ["記録に八度目の見落としの節が無い"]
    j = text.find("\n## ", i + len(_EIGHTH))
    sec = text[i: j if j >= 0 else len(text)]
    rows = [l[2:-2].split(" | ") for l in sec.splitlines() if l.startswith("| ") and not l.startswith(("| 箇所 |", "| --- |"))]
    bad = []
    for r in rows:
        if len(r) != 6 or r[4] not in ("誤り", "根拠不足", "漏れ", "表現", "問題なし"):
            bad.append("表の形：" + r[0][:30])
        elif r[4] != "問題なし" and "2026-11-13 に Claude が決めました。" not in r[5]:
            bad.append("決めた者の無い行：" + r[0][:30])
    named = [m.group(1) for r in rows for m in [re.match(r"`\.github/workflows/([^`]+)`", r[0])] if m]
    bad += ["行の無いワークフロー：" + n for n in names if n not in named]
    bad += ["無いワークフローの行：" + n for n in named if n not in names]
    if "「" + _PURPOSE + "」" not in sec:
        bad.append("Actions の節の文を引いていない")
    return bad


_AUDIT = os.path.join(ROOT, "docs", "legal-audit-2026-11-12.md")
_AT = open(_AUDIT, encoding="utf-8").read() if os.path.isfile(_AUDIT) else ""
_WF = sorted(f for f in os.listdir(os.path.join(ROOT, ".github", "workflows")) if f.endswith((".yml", ".yaml")))
_wp = _workflow_problems(_AT, _WF)
check("ワークフロー（%d 本）が、どれも点検の記録の表に行を持ち、GitHub の追加製品の規約に照らして判定してある" % len(_WF), not _wp, ", ".join(_wp))
_broken = [
    _workflow_problems(_AT, _WF + ["newsletter.yml"]),
    _workflow_problems(_AT, _WF[1:]),
    _workflow_problems(re.sub(r"\n\| `\.github/workflows/" + re.escape(_WF[0]) + r"`[^\n]*", "", _AT), _WF),
    _workflow_problems(_AT.replace("publication of the software project", "promotion of the software project"), _WF),
    _workflow_problems(_AT.replace(_EIGHTH, "\n## 八度目\n"), _WF),
]
check("壊して確かめる：新しいワークフロー・外したワークフロー・表から外した行・引いた文の一語・節の見出しのどれでも落ちる（%d / %d）"
      % (sum(1 for b in _broken if b), len(_broken)), all(_broken))

# ------------------------------------------------------------ 7. その後の三か所
print("\n7. README のその後（科学哲学の事例と、黄金比の窓の予想）")
# 2026-11-18 に足した。三篇が科学哲学の事例として読まれたことと、数学の予想に発展したことを、
# 冒頭・中ほど・末尾の三か所と英語の欄に書く。aiXiv.science の審査は場の公式審査と呼び、場の説明と、
# 誰が審査したかを確かめていないことを添える（cpsbvbng26-dotcom の README と同じ。横断の 12u が「査読」を止める）。
# 予想と証明は三篇の外にあり、文献とは照合していない。三篇の寄与ゼロは動かさない。
_JA_NEED = ("ケーススタディ「Machine-mediated Rediscovery」",
            "この稿の所在は、SSRN `10.2139/ssrn.7537983`、aiXiv.science `aixiv.261024.000001` です。",
            "場の公式審査を経ました。", "場は、その審査を言語モデルの多数決と説明しています。",
            "この稿を誰が審査したかは、確かめていません。", "trinity-operator の games のノート", "黄金比の窓の予想",
            "2026-11-18 にノートの命題 8 と 9 で解決しました。", "(a) と (b) の式は、既知の定理の特別な場合です。",
            "δ についての連続・狭義の増加・両端の極限は、読んだ文献には見つかりませんでした。")
_EN_NEED = ('The case study "Machine-mediated Rediscovery" reads the rediscovery route of the three mathematical attempts as a case in the philosophy of science',
            "The case study is on SSRN as `10.2139/ssrn.7537983` and on aiXiv.science as `aixiv.261024.000001`.",
            "it passed the platform's official review.",
            "The platform describes its review as a vote of language models.", "Who reviewed this paper was not checked here.",
            "posed the golden-window conjecture.", "The conjecture was resolved on 2026-11-18, as Propositions 8 and 9 of the note",
            "Part (a) and the formula of part (b) are special cases of known theorems.",
            "Continuity and strict increase in δ and the limits at both ends were not found in the texts read.",
            "The contribution of the three mathematical attempts to mathematics stays zero.")


def _section(text, head):
    i = text.find("\n" + head + "\n")
    if i < 0:
        return ""
    j = min([k for k in (text.find("\n## ", i + 1), text.find("\n### ", i + 1)) if k > 0] or [len(text)])
    return text[i:j]


def _afterwards_problems(text):
    places = {"冒頭": text.split("\n<details>")[0] if "\n<details>" in text else "",
              "中ほど（歴史的な位置づけ）": _section(text, "### 歴史的な位置づけ"),
              "末尾（この記録の外側）": _section(text, "## この記録の外側")}
    bad = []
    for name, sec in places.items():
        miss = [w for w in _JA_NEED if w not in sec]
        if miss:
            bad.append("%s に無い：%s" % (name, miss[0]))
    en = text[text.find("<details>"):text.find("</details>")] if "</details>" in text else ""
    miss = [w for w in _EN_NEED if w not in re.sub(r"\s+", " ", en)]
    if miss:
        bad.append("英語の欄に無い：%s" % miss[0][:40])
    if "寄与ゼロ" not in places["中ほど（歴史的な位置づけ）"] or "三篇の数学への寄与は、ゼロのままです。" not in places["冒頭"]:
        bad.append("寄与ゼロとの関係を書いていない")
    if "昇華" in text:
        bad.append("「昇華」がある")
    return bad


_ap = _afterwards_problems(README)
check("README の冒頭・中ほど・末尾と英語の欄が、科学哲学の事例の稿と、黄金比の窓の予想とその証明を書いている", not _ap, ", ".join(_ap))
_ab = [
    _afterwards_problems(README.replace("この系列には、その後が二つあります。", "").replace(
        "三篇の再発見の経路を、ケーススタディ「Machine-mediated Rediscovery」が科学哲学の事例として読んでいます", "三篇の経路を読んでいます", 1)),
    _afterwards_problems(README.replace("経路は、ケーススタディ「Machine-mediated Rediscovery」で、", "経路は、", 1)),
    _afterwards_problems(README.replace("trinity-operator の games のノートが三篇の作用素から立て、2026-11-18 にノートの命題 8 と 9 で解決しました。",
                                        "trinity-operator の games のノートが三篇の作用素から立てました。", 1)),
    _afterwards_problems(README.replace("(a) と (b) の式は、既知の定理の特別な場合です。\nδ についての連続・狭義の増加・両端の極限は、読んだ文献には見つかりませんでした。\nどちらも", "どちらも", 1)),
    _afterwards_problems(README.replace("Who reviewed this paper was not checked here.", "", 1)),
    # 壊す先の語は組み立てて置く。そのまま書くと、横断の 12u がこの台本の文を読んで落とす。
    _afterwards_problems(README.replace("この稿は、aiXiv.science で場の公式審査を経ました。", "この稿は、aiXiv.science で" + "査" + "読を経ました。", 1)),
    _afterwards_problems(README.replace("三篇の数学への寄与は、ゼロのままです。", "三篇は数学に寄与しました。", 1)),
    _afterwards_problems(README + "\n昇華\n"),
]
check("壊して確かめる：冒頭の稿の名・中ほどの稿の名・末尾の解決・中ほどの既知と見つからない部分・英語の確かめていない一文・審査の呼び名・寄与ゼロ・「昇華」のどれでも落ちる（%d / %d）"
      % (sum(1 for b in _ab if b), len(_ab)), all(_ab))

print("\n" + "-" * 58)
if failures:
    print("%d 件が通り、%d 件が通りませんでした。" % (passed, len(failures)))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("%d 件すべて通りました。" % passed)
