CC      = x86_64-w64-mingw32-gcc
HOSTCC  = gcc

TARGET  = prologin.exe
SRC     = src/main.c src/image.c src/rc4.c
OBJ     = $(SRC:.c=.o)
DEP     = $(OBJ:.o=.d)

CFLAGS  = -Wall -Wextra -O2 -municode -MMD -MP
LDFLAGS = -mwindows -municode
LDLIBS  = -lgdi32 -luser32

IMG     = images/waraningyou.bmp
KEY     = Prologin2027

CLEAR_HDR  = genere_flag/image_data.h
CRYPT_TOOL = genere_flag/gen_crypt
CRYPT_HDR  = src/image_data.h

all: $(TARGET)

$(TARGET): $(OBJ)
	$(CC) $(LDFLAGS) $^ -o $@ $(LDLIBS)
	rm -f $(OBJ) $(DEP)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

$(CLEAR_HDR): $(IMG)
	mkdir -p genere_flag
	cd $(dir $<) && xxd -i $(notdir $<) \
	| sed -e 's/^unsigned char .*\[\]/static const unsigned char img_data[]/' \
	      -e 's/^unsigned int .*_len/static const unsigned int img_len/' \
	> ../$@

$(CRYPT_TOOL): genere_flag/gen_crypt.c $(CLEAR_HDR)
	$(HOSTCC) -O2 -I genere_flag genere_flag/gen_crypt.c -o $@

$(CRYPT_HDR): $(CRYPT_TOOL)
	mkdir -p src
	$(CRYPT_TOOL) "$(KEY)" > $@

src/image.o: $(CRYPT_HDR)

clean:
	rm -f $(OBJ) $(DEP) $(TARGET)
	rm -f $(CRYPT_TOOL) $(CRYPT_HDR) $(CLEAR_HDR)

.PHONY: all clean

-include $(DEP)
