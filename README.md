# flattenProtect

## Exemples
./main.py src/executable/helloASM.exe
./main.py src/executable/helloC.exe --start 0x1400015f1
./main.py src/executable/chall.exe --start 0x0004016c0

## Problems
modify miasm/miasm/arch/x86/arch.py
```
# addop("cvttsd2si",[bs8(0x0f), bs8(0x2c), pref_f2]
#       + rmmod(reg, rm_arg_xmm_m64))

addop("cvttsd2si",[bs8(0x0f), bs8(0x2c), pref_f2]
    + rmmod(reg_modrm, rm_arg_xmm_m64))
```
