#!/usr/bin/env python3
import sys

def finish_replacements(content):
    content = content.replace("inferior to recurrence — the two remain consistently ordered", "inferior to recurrence; the two remain consistently ordered")
    content = content.replace("merely reduced memory — the earlier draft asserted a saving from 14.8&nbsp;GB to 7.9&nbsp;GB without any measurement behind it;", "merely reduced memory (an earlier draft had claimed a saving from 14.8&nbsp;GB to 7.9&nbsp;GB without empirical measurement);")
    content = content.replace("at the throughput this task requires — a forecaster consumes", "at the throughput this task requires: a forecaster consumes")
    return content

if __name__ == "__main__":
    for filepath in sys.argv[1:]:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        updated = finish_replacements(content)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"Finished: {filepath}")
