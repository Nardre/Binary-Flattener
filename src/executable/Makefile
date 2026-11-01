ASM = nasm
ASMFLAGS = -f win64

CC = x86_64-w64-mingw32-gcc
CFLAGS = -Wall -Wextra -O0
LDFLAGS = -nostdlib -lkernel32

TARGETS = helloASM.exe helloC.exe flattener.exe

ASM_HELLO_SRC = src/hello.asm
ASM_FLATTENER_SRC = src/flattener.asm
C_SRC = src/hello.c

ASM_HELLO_OBJ = src/hello.obj
ASM_FLATTENER_OBJ = src/flattener.obj

all: $(TARGETS)

helloASM.exe: $(ASM_HELLO_OBJ)
	$(CC) $(ASM_HELLO_OBJ) -o $@ $(LDFLAGS)

flattener.exe: $(ASM_FLATTENER_OBJ)
	$(CC) $(ASM_FLATTENER_OBJ) -o $@ $(LDFLAGS)

src/%.obj: src/%.asm
	$(ASM) $(ASMFLAGS) $< -o $@

helloC.exe: $(C_SRC)
	$(CC) $(CFLAGS) $< -o $@

clean:
	rm -f $(ASM_HELLO_OBJ) $(ASM_FLATTENER_OBJ) $(TARGETS)

.PHONY: all clean
