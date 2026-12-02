#!/usr/bin/env bash
python main.py --help
python main.py -i data/input.json -o data/output.json --mode process --category electronics --discount 10 --tax 0.2 -v
python main.py -i data/input.json --mode analyze --discount 15
python main.py -i data/input.json --mode stats