# Binary Flattener

## Write up
More information here: https://nardre.com/Project/Binary-Flattener

## Installation

```bash
pip install -e .
```

## Exemples
```bash
./main.py src/executable/helloASM.exe # simple NASM x86-64 (Win64 ABI) script
./main.py src/executable/helloC.exe --start 0x1400015f1 # simple C script
./main.py src/executable/chall.exe --start 0x0004016c0 # C (Windows GUI) script
```
