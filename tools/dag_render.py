#!/usr/bin/python3
"""Shim — 共用主程序在 ~/Projects/IDCM-Original/dag_engine/dag_engine.py
（一套程序、每版本一套 database：<repo>/dag/dag.json）。
此檔只傳 --version v11.0，唔再持有任何邏輯。"""
import os
import subprocess
import sys

ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                      "dag_engine", "dag_engine.py")
SUB = "render"
argv = [SUB, "--version", "v11.0"] + sys.argv[1:]
sys.exit(subprocess.run(["/usr/bin/python3", ENGINE, *argv]).returncode)
