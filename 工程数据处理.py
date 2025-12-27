import csv
from collections import defaultdict

# 定义关键词
road_keywords = ["道路", "公路", "养护", "提档"]
pipe_keywords = ["管道", "管廊", "管网", "管线"]

# 初始化：每个人 => {总次数, 道路类次数, 管道类次数}
stats = defaultdict(lambda: {"总次数": 0, "道路类": 0, "管道类": 0})

with open("公示结果.csv", "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
        title = row["title"]
        people_str = row["people"]
        names = set(name.strip() for name in people_str.split("、") if name.strip())  # 去重

        is_road = any(keyword in title for keyword in road_keywords)
        is_pipe = any(keyword in title for keyword in pipe_keywords)

        for name in names:
            stats[name]["总次数"] += 1
            if is_road:
                stats[name]["道路类"] += 1
            if is_pipe:
                stats[name]["管道类"] += 1

# 输出 CSV 文件
with open("专家评委参与分类统计.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "出现记录数", "道路类项目记录数", "管道类项目记录数"])
    for name, counts in stats.items():
        writer.writerow([name, counts["总次数"], counts["道路类"], counts["管道类"]])

print("✅ 成功生成：专家评委参与分类统计1231252.csv")
