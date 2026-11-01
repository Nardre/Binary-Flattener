default rel

extern GetStdHandle
extern WriteConsoleA
extern ExitProcess

global main

section .data
    liste       dd 0x1A2B3C4D, 0xDEADBEEF, 0x00000042, 0xCAFEBABE, 0x12345678
    TAILLE      equ 5
    hexchars    db "0123456789ABCDEF"

section .bss
    buffer      resb 10
    written     resd 1
    hStdout     resq 1

section .text
main:
    sub     rsp, 40
    mov     ecx, -11
    call    GetStdHandle

    mov     [hStdout], rax
    xor     r12d, r12d

.boucle:
    cmp     r12d, TAILLE
    jge     .fin

    lea     rax, [liste]
    mov     ecx, [rax + r12*4]
    call    print_hex
    inc     r12d
    jmp     .boucle

.fin:
    xor     ecx, ecx
    call    ExitProcess

print_hex:
    push    rbx
    sub     rsp, 48

    mov     eax, ecx
    mov     ecx, 8
    lea     r8, [hexchars]
    lea     r9, [buffer]
.conv:
    rol     eax, 4
    mov     edx, eax
    and     edx, 0xF
    mov     dl, [r8 + rdx]
    mov     [r9], dl
    inc     r9
    dec     ecx
    jnz     .conv
    mov     byte [r9], 13
    mov     byte [r9 + 1], 10

    mov     rcx, [hStdout]
    lea     rdx, [buffer]
    mov     r8d, 10
    lea     r9, [written]
    mov     qword [rsp + 32], 0
    call    WriteConsoleA

    add     rsp, 48
    pop     rbx
    ret
