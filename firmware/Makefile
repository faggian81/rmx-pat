# Firmware RMX PaT per Daisy Seed2 DFM (libDaisy + DaisySP).
# Prima volta: git submodule update --init --recursive
#              make -C lib/libDaisy && make -C lib/DaisySP
# Poi:         make            (compila)
#              make program-dfu (carica via USB: tieni BOOT, premi RESET, rilascia BOOT)

TARGET = rmx-pat

CPP_SOURCES = src/main.cpp

LIBDAISY_DIR ?= lib/libDaisy
DAISYSP_DIR ?= lib/DaisySP

OPT = -O2

SYSTEM_FILES_DIR = $(LIBDAISY_DIR)/core
include $(SYSTEM_FILES_DIR)/Makefile
