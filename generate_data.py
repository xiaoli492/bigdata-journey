import random
import string

# 生成 100 万行倾斜数据
with open("skew_data.txt", "w") as f:
    for i in range(1000000):
        if i < 800000:
            key = "hot_key"
        else:
            key = "long_tail_" + ''.join(random.choices(string.ascii_letters, k=5))
        value = str(i)
        f.write(f"{key},{value}\n")
print("数据生成完毕！")

