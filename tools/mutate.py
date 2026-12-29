"""变异验证辅助：临时替换一行或多行实现 → 跑指定测试 → 无论如何还原原文件。

用法：
    python tools/mutate.py <pytest节点> "<相对路径>|<原字符串>|<新字符串>" [...]

判读标准：pytest 返回非 0（测试变红）＝变异被抓到，测试有效；
返回 0（仍绿）＝断言太弱，或该变异被另一道防线兜住。
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    test_node, *specs = sys.argv[1:]
    changes = []
    for spec in specs:
        parts = spec.split("|", 2)
        if len(parts) != 3:
            print(f"FAIL: 参数格式应为 <相对路径>|<原字符串>|<新字符串>: {spec}")
            return 2
        rel_path, old, new = parts
        target = ROOT / rel_path
        original = target.read_text(encoding="utf-8")
        count = original.count(old)
        if count != 1:
            print(f"FAIL: {rel_path} 中目标字符串出现 {count} 次（应为 1 次），未执行变异")
            return 2
        changes.append((target, original, old, new))

    try:
        for target, original, old, new in changes:
            target.write_text(original.replace(old, new, 1), encoding="utf-8")
            print(f"MUTATION: {target.relative_to(ROOT)} | {old} -> {new}")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_node, "-q", "--tb=no"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        summary = (result.stdout + result.stderr).strip().splitlines()[-1]
        print(f"TEST: {test_node}")
        print(f"EXIT={result.returncode} | {summary}")
        print("VERDICT:", "变异被抓到（测试有效）" if result.returncode != 0 else "变异未被抓到（断言太弱或被另一道防线兜住）")
        return 0 if result.returncode != 0 else 1
    finally:
        for target, original, _, _ in changes:
            target.write_text(original, encoding="utf-8")
            print("RESTORED:", target.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
