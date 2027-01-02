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

vpath %.c src bench $(CMSIS)/device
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

# Simple bench LED/multimeter test (standalone; does not use the driver sources)
BENCH_TARGET := led_test
BENCH_OBJS   := $(BUILD)/led_test.o $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o

bench: $(BUILD)/$(BENCH_TARGET).bin
	$(SIZE) $(BUILD)/$(BENCH_TARGET).elf

$(BUILD)/$(BENCH_TARGET).elf: $(BENCH_OBJS)
	$(CC) $(MCU) -T ld/stm32f411xe.ld -Wl,--gc-sections -Wl,--no-warn-rwx-segments \
		-Wl,-Map=$(BUILD)/$(BENCH_TARGET).map --specs=nano.specs $^ -o $@

clean:
	rm -rf $(BUILD)

# GPS bench test (GY-NEO7MV on USART1, 9600) — standalone target
GPS_TARGET := gps_test
GPS_OBJS   := $(BUILD)/gps_test.o $(BUILD)/clock.o $(BUILD)/systick.o $(BUILD)/usart.o \
              $(BUILD)/led.o $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o

gpsbench: $(BUILD)/$(GPS_TARGET).bin
	$(SIZE) $(BUILD)/$(GPS_TARGET).elf

$(BUILD)/$(GPS_TARGET).elf: $(GPS_OBJS)
	$(CC) $(LDFLAGS) $^ -o $@

.PHONY: gpsbench

# all-module bench monitor (GPS + GY-63 + INA219) — standalone target
MON_TARGET := all_test
MON_OBJS   := $(BUILD)/all_test.o $(BUILD)/clock.o $(BUILD)/systick.o $(BUILD)/usart.o \
              $(BUILD)/led.o $(BUILD)/i2c.o $(BUILD)/ms5611.o $(BUILD)/ina219.o \
              $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o

monitor: $(BUILD)/$(MON_TARGET).bin
	$(SIZE) $(BUILD)/$(MON_TARGET).elf

$(BUILD)/$(MON_TARGET).elf: $(MON_OBJS)
	$(CC) $(LDFLAGS) $^ -o $@

.PHONY: monitor


# microSD bench test (SPI2) — standalone target
SD_TARGET := sd_test
SD_OBJS   := $(BUILD)/sd_test.o $(BUILD)/clock.o $(BUILD)/systick.o $(BUILD)/led.o \
             $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o

sdbench: $(BUILD)/$(SD_TARGET).bin
	$(SIZE) $(BUILD)/$(SD_TARGET).elf

$(BUILD)/$(SD_TARGET).elf: $(SD_OBJS)
	$(CC) $(LDFLAGS) $^ -o $@


# user I/O bench test — standalone target
io_test: $(BUILD)/io_test.bin
	$(SIZE) $(BUILD)/io_test.elf

$(BUILD)/io_test.elf: $(BUILD)/io_test.o $(BUILD)/clock.o $(BUILD)/systick.o \
                      $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o
	$(CC) $(LDFLAGS) $^ -o $@


# E22 LoRa bench test — standalone target
e22_test: $(BUILD)/e22_test.bin
	$(SIZE) $(BUILD)/e22_test.elf

$(BUILD)/e22_test.elf: $(BUILD)/e22_test.o $(BUILD)/clock.o $(BUILD)/systick.o \
                       $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o
	$(CC) $(LDFLAGS) $^ -o $@


# Power stage bench test (#58) — standalone target
power_test: $(BUILD)/power_test.bin
	$(SIZE) $(BUILD)/power_test.elf

$(BUILD)/power_test.elf: $(BUILD)/power_test.o $(BUILD)/clock.o $(BUILD)/systick.o \
                         $(BUILD)/led.o $(BUILD)/i2c.o $(BUILD)/ina219.o \
                         $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o
	$(CC) $(LDFLAGS) $^ -o $@


# E22 air-link bench test — standalone target
e22_link: $(BUILD)/e22_link.bin
	$(SIZE) $(BUILD)/e22_link.elf

$(BUILD)/e22_link.elf: $(BUILD)/e22_link.o $(BUILD)/clock.o $(BUILD)/systick.o \
                       $(BUILD)/i2c.o $(BUILD)/ina219.o \
                       $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o
	$(CC) $(LDFLAGS) $^ -o $@


# Field telemetry over the E22 (GPS + baro + INA -> LoRa once a second) — standalone target
field_test: $(BUILD)/field_test.bin
	$(SIZE) $(BUILD)/field_test.elf

$(BUILD)/field_test.elf: $(BUILD)/field_test.o $(BUILD)/clock.o $(BUILD)/systick.o \
                         $(BUILD)/usart.o $(BUILD)/led.o $(BUILD)/i2c.o $(BUILD)/ms5611.o \
                         $(BUILD)/ina219.o $(BUILD)/system_stm32f4xx.o $(BUILD)/startup_stm32f411xe.o
	$(CC) $(LDFLAGS) $^ -o $@

# short bench aliases — with real prerequisites (a .PHONY name with no rule is a silent no-op)
.PHONY: linkbench powerbench e22bench iobench fieldbench
linkbench: e22_link
powerbench: power_test
e22bench: e22_test
iobench: io_test
fieldbench: field_test

.PHONY: sdbench monitor gpsbench all size flash clean bench
