default rel

extern GetStdHandle
extern WriteConsoleA
extern ExitProcess

section .bss
    written resq 1

section .data
    msg db "Hello World!", 13, 10, 0
    msg_len equ $ - msg - 1

    ind dq 0
    address dq 0
    jump_table dq flattener_1, flattener_2, flattener_3, flattener_4, flattener_5,
               dq flattener_6, flattener_7, flattener_8, flattener_9, flattener_10

section .text
    global main

main:
    sub rsp, 0x48
    mov qword [ind], 0
    mov qword [address], 0

handler:
    push rax
    push rcx
    push rsi
    lea rax, [rel jump_table]
    mov rcx, [ind]
    mov rsi, [rax + rcx * 8]
    mov qword [address], rsi
    pop rsi
    pop rcx
    pop rax
    jmp [address]

flattener_1:
    mov rcx, 0xFFFFFFFFFFFFFFF5
    mov qword [ind], 1
    jmp handler

flattener_2:
    call GetStdHandle
    mov qword [ind], 2
    jmp handler

flattener_3:
    mov rcx, rax
    mov qword [ind], 3
    jmp handler

flattener_4:
    lea rdx, [rel msg]
    mov qword [ind], 4
    jmp handler

flattener_5:
    mov r8, msg_len
    mov qword [ind], 5
    jmp handler

flattener_6:
    lea r9, [rel written]
    mov qword [ind], 6
    jmp handler

flattener_7:
    mov qword [rsp + 0x20], 0
    mov qword [ind], 7
    jmp handler

flattener_8:
    call WriteConsoleA
    mov qword [ind], 8
    jmp handler

flattener_9:
    xor rcx, rcx
    mov qword [ind], 9
    jmp handler

flattener_10:
    call ExitProcess
