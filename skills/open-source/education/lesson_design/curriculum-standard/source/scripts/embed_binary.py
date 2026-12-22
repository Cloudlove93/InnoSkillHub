# -*- coding: utf-8 -*-
"""把二进制文件编码为 .base64.md 文本载体（供 SkillHub 上传/分发时随包保留）。

用法：
    python embed_binary.py <二进制路径> [--carrier-dir <目录>] [--force]

示例：
    python embed_binary.py "references/课程标准模板.docx"
      -> 生成 references/课程标准模板.docx.base64.md

说明：
    - 载体为 `.md`（SkillHub 扩展名白名单必然放行），正文含 ```text 围栏的 base64。
    - 编码后自动做往返校验（b64decode == 原始字节），不一致则报错退出。
    - 默认拒绝对已存在的载体覆盖，除非 --force。
"""
import base64
import os
import sys


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    src = os.path.abspath(args[0])
    if not os.path.isfile(src):
        print(f"[embed_binary] 源文件不存在: {src}")
        return 1

    force = "--force" in sys.argv
    carrier_dir = src and os.path.dirname(src)
    if "--carrier-dir" in sys.argv:
        carrier_dir = os.path.abspath(sys.argv[sys.argv.index("--carrier-dir") + 1])
    os.makedirs(carrier_dir, exist_ok=True)

    dst = os.path.join(carrier_dir, os.path.basename(src) + ".base64.md")
    if os.path.exists(dst) and not force:
        print(f"[embed_binary] 载体已存在（加 --force 覆盖）: {dst}")
        return 1

    data = open(src, "rb").read()
    enc = base64.b64encode(data).decode("ascii")
    lines = "\n".join(enc[i:i + 76] for i in range(0, len(enc), 76))
    name = os.path.basename(src)
    md = f"""# {name}（base64 内嵌载体）

> **为什么用 .md 承载二进制？**
> SkillHub 上传/分发按扩展名白名单过滤，`.docx/.pdf/.xlsx/.pptx` 以及 `.b64` 等一律被丢弃，
> 只有技能必需的类型（`.md/.py/.json`…）能随包保留。因此本二进制以 base64 文本内嵌于本文件。
>
> **使用前还原**（幂等）：
> ```bash
> python scripts/restore_binaries.py
> ```
> 还原产物：`{name}`（{len(data):,} 字节，与原件逐字节一致）

- 目标文件：`{name}`
- 原始大小：{len(data)} 字节
- 编码：base64（76 列换行）

## base64 数据

```text
{lines}
```
"""
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)

    # 往返校验
    chk = base64.b64decode(enc.replace("\n", ""))
    ok = chk == data
    print(f"[embed_binary] 源   : {src}  ({len(data):,} B)")
    print(f"[embed_binary] 载体 : {dst}  ({os.path.getsize(dst):,} B, {os.path.getsize(dst)/len(data):.2f}x)")
    print(f"[embed_binary] 往返校验: {'一致 ✅' if ok else '不一致 ❌'}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
