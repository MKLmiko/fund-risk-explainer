import argparse
import re
import sys
import csv

RISK_RULES = [
    {
        "keywords": ["信用违约", "信用风险", "债券违约", "兑付困难"],
        "category": "信用风险",
        "desc": "债券发行方无法按时兑付本息，基金净值会下跌，分级B会被放大亏损。"
    },
    {
        "keywords": ["杠杆", "分级", "天盈B", "放大收益", "杠杆率"],
        "category": "分级杠杆风险",
        "desc": "B份额自带杠杆，上涨收益放大，下跌亏损也会放大，极端情况可能承担全部损失。"
    },
    {
        "keywords": ["份额配比", "比例变化"],
        "category": "份额配比变动风险",
        "desc": "A、B份额比例变化，会改变杠杆水平，净值波动特性随之变化。"
    },
    {
        "keywords": ["折溢价", "交易价格", "偏离净值", "上市交易"],
        "category": "折溢价交易风险",
        "desc": "场内交易价格和基金净值不一致，买入时溢价会承担价格回归带来的亏损。"
    },
    {
        "keywords": ["转型", "转换为", "风险收益特征变化"],
        "category": "基金转型风险",
        "desc": "产品到期转型之后，运作方式、风险收益特点会发生改变。"
    },
    {
        "keywords": ["存托凭证"],
        "category": "存托凭证投资风险",
        "desc": "除普通股票风险之外，额外承担存托凭证对应的特殊制度、跨境相关风险。"
    },
    {
        "keywords": ["流动性风险"],
        "category": "流动性风险",
        "desc": "资产难以快速卖出变现，卖出时可能折价，冲击净值。"
    },
    {
        "keywords": ["利率风险"],
        "category": "利率风险",
        "desc": "市场利率上行，债券价格通常下跌，债基净值承压。"
    },
    {
        "keywords": ["市场风险"],
        "category": "市场系统性风险",
        "desc": "宏观市场波动带来资产价格整体下跌，单只基金难以规避。"
    },
    {
        "keywords": ["新股申购", "新股发行"],
        "category": "新股投资风险",
        "desc": "新股破发、发行放缓会带来收益不及预期甚至亏损。"
    },
    {
        "keywords": ["资产支持证券", "ABS"],
        "category": "资产支持证券风险",
        "desc": "资产支持证券存在基础资产违约、现金流不确定、估值复杂等风险。"
    },
    {
        "keywords": ["估值偏差"],
        "category": "估值偏差风险",
        "desc": "资产估值结果可能与实际可变现价格存在差异，影响基金净值准确性。"
    },
    {
        "keywords": ["管理风险"],
        "category": "管理风险",
        "desc": "基金经理、投研团队判断失误、内控或管理制度缺陷，会拖累基金收益。"
    },
    {
        "keywords": ["估值风险"],
        "category": "估值风险",
        "desc": "资产估值方法存在局限性，估算价格和真实可卖出价格有差异。"
    },
    {
        "keywords": ["再投资风险"],
        "category": "再投资风险",
        "desc": "债券收到利息、本金后，只能投向收益率更低的产品，收益下降。"
    },
    {
        "keywords": ["购买力风险"],
        "category": "购买力风险（通胀风险）",
        "desc": "通胀走高，就算基金拿到正收益，实际买到的东西反而变少。"
    },
    {
        "keywords": ["政策风险"],
        "category": "政策风险",
        "desc": "宏观、行业政策变动，引发市场波动，影响基金资产价格。"
    },
    {
        "keywords": ["经济周期风险"],
        "category": "经济周期风险",
        "desc": "经济景气度轮动下行，上市公司盈利变差，持仓资产价格承压。"
    },
    {
        "keywords": ["上市公司经营风险"],
        "category": "上市公司经营风险",
        "desc": "持仓企业经营不善、盈利下滑，股价下跌，拖累基金净值。"
    }
]


def extract_snippet(full_text, keyword, window=120):
    """截取关键词附近一小段文本，避免输出整段长篇原文"""
    idx = full_text.find(keyword)
    if idx == -1:
        return full_text[:180]
    start = max(0, idx - window)
    end = min(len(full_text), idx + len(keyword) + window)
    snippet = full_text[start:end]
    snippet = snippet.replace("\n", " ").strip()
    return snippet


def try_read_file(file_path):
    encodings = ["utf-8", "gbk"]
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise RuntimeError("文件编码无法识别，请检查文件。")


def split_paragraphs(text: str):
    paragraphs = re.split(r"\n\s*\n", text.strip())
    return [p.strip() for p in paragraphs if p.strip()]


def match_risk_text(text: str):
    matched = []
    for rule in RISK_RULES:
        for kw in rule["keywords"]:
            if kw in text:
                matched.append((rule, kw))
                break
    return matched


def unique_risk_list(risk_with_keyword):
    seen = set()
    out = []
    for r, kw in risk_with_keyword:
        if r["category"] not in seen:
            seen.add(r["category"])
            out.append((r, kw))
    return out


def interactive_input():
    print("请粘贴全部风险文本，完成后直接按 Ctrl+D（Mac/Linux）或 Ctrl+Z 回车（Windows）结束输入：")
    return sys.stdin.read()


def export_md(results, out_path=None):
    md = "# 基金风险通俗解读结果\n\n"
    for item in results:
        md += f"## {item['category']}\n原文片段：{item['snippet']}\n通俗解读：{item['desc']}\n\n"
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(md)
    else:
        print(md)


def export_csv(results, out_path=None):
    rows = [["风险类别", "原文片段", "通俗解读"]]
    for item in results:
        rows.append([item["category"], item["snippet"], item["desc"]])
    if out_path:
        with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(rows)
    else:
        for r in rows:
            print(r)


def main():
    parser = argparse.ArgumentParser(description="基金风险通俗解读工具")
    parser.add_argument("--input", help="风险文本 txt 文件路径")
    parser.add_argument("--format", choices=["md", "csv", "console"], default="console")
    parser.add_argument("--output", help="结果输出文件")
    parser.add_argument("--interactive", action="store_true", help="交互模式，直接粘贴文本")
    args = parser.parse_args()

    raw_text = ""
    try:
        if args.interactive:
            raw_text = interactive_input()
        elif args.input:
            raw_text = try_read_file(args.input)
        else:
            parser.print_help()
            return

        if not raw_text.strip():
            print("提示：输入内容为空！")
            return

        paragraphs = split_paragraphs(raw_text)
        all_matched = []

        for p in paragraphs:
            matches = match_risk_text(p)
            all_matched.extend(matches)

        unique_matches = unique_risk_list(all_matched)
        final_result = []
        for risk, keyword in unique_matches:
            snip = extract_snippet(p, keyword)
            final_result.append({
                "category": risk["category"],
                "snippet": snip,
                "desc": risk["desc"]
            })

        if not final_result:
            print("未识别到匹配的风险类别。")
            return

        if args.format == "console":
            for item in final_result:
                print(f"\n【风险类别】{item['category']}")
                print(f"原文片段：{item['snippet']}")
                print(f"通俗解读：{item['desc']}")
        elif args.format == "md":
            export_md(final_result, args.output)
        elif args.format == "csv":
            export_csv(final_result, args.output)

    except FileNotFoundError:
        print("错误：找不到指定的文件，请确认路径。")
    except PermissionError:
        print("错误：没有文件读写权限。")
    except RuntimeError as e:
        print(f"读取文件失败：{e}")
    except Exception as e:
        print(f"程序异常：{e}")


if __name__ == "__main__":
    main()


