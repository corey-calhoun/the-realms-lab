#!/usr/bin/env python3
import sys

from realms_lab.cli import main

raise SystemExit(main(["deploy", *sys.argv[1:]]))
