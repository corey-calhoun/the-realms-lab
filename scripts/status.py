#!/usr/bin/env python3
import sys

from realms_lab.cli import main

raise SystemExit(main(["status", *sys.argv[1:]]))
