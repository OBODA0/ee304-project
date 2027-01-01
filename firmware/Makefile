PREFIX  ?= arm-none-eabi-
CC      := $(PREFIX)gcc
OBJCOPY := $(PREFIX)objcopy
SIZE    := $(PREFIX)size

TARGET  := firmware
BUILD   := build
CMSIS   := third_party/cmsis

MCU      := -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard
INCLUDES := -Iinc -I$(CMSIS)/core -I$(CMSIS)/device
CFLAGS   := $(MCU) -DSTM32F411xE $(INCLUDES) -Og -g3 -Wall -Wextra -std=c11 \
            -ffunction-sections -fdata-sections -fno-common
LDFLAGS  := $(MCU) -T ld/stm32f411xe.ld -Wl,--gc-sections -Wl,--no-warn-rwx-segments \
            -Wl,-Map=$(BUILD)/$(TARGET).map --specs=nano.specs

C_SRCS := $(wildcard src/*.c) $(CMSIS)/device/system_stm32f4xx.c
S_SRCS := $(CMSIS)/device/startup_stm32f411xe.s

OBJS := $(addprefix $(BUILD)/,$(notdir $(C_SRCS:.c=.o) $(S_SRCS:.s=.o)))

vpath %.c src $(CMSIS)/device
vpath %.s $(CMSIS)/device

all: $(BUILD)/$(TARGET).elf $(BUILD)/$(TARGET).bin $(BUILD)/$(TARGET).hex

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/%.o: %.c | $(BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.s | $(BUILD)
	$(CC) $(MCU) -c $< -o $@

$(BUILD)/$(TARGET).elf: $(OBJS)
	$(CC) $(LDFLAGS) $^ -o $@

$(BUILD)/%.bin: $(BUILD)/%.elf
	$(OBJCOPY) -O binary $< $@

$(BUILD)/%.hex: $(BUILD)/%.elf
	$(OBJCOPY) -O ihex $< $@

size: $(BUILD)/$(TARGET).elf
	$(SIZE) $<

flash: $(BUILD)/$(TARGET).bin
	st-flash write $(BUILD)/$(TARGET).bin 0x08000000

clean:
	rm -rf $(BUILD)

.PHONY: all size flash clean
