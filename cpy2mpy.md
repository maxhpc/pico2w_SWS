#
# Swithing from CircuitPython to MicroPython instructions

##
## Principal changes:

1) The internal storage file structure changed as follows:
```
main.py       (storage/main.py)       -- Main MicroPython's code
settings.json (storage/settings.json) -- Settings
calib_amb.json                        -- Ambient noise calibration data, creates during first run
cnxt.json                             -- Deepsleep saved context data, creates/updates on each deepsleep cycle

In comparison to the CircuitPython's firmware, boot.py is no more needed, main.py is used instead of code.py. Settings uses json format instead of toml.
```
2) Manipulating with files on the internal storage is only possible via python's Adafruit MicroPython tool -- ampy.
However ampy tool has quite explicit help info, here is some guide how to use it:
```
ampy -p /dev/ttyACMx put <local file>                 -- write/overwrite file to internal storage
ampy -p /dev/ttyACMx get <remote file> > <local file> -- retrieve file from internal storage
ampy -p /dev/ttyACMx rm <remote file>                 -- remove file from internal storage
```

##
## Steps to actually switch to MicroPython
1) Download and flash latest (even better preview build that is what I use) Micropython's [firmware](https://micropython.org/download/RPI_PICO2_W). ***This step will wipe the internal storage!!!***
2) Update (pull) git repository
3) adjust storage/settings.json
4) Upload storage/main.py and storage/settings.json into internal storage using ampy.
<!--
vim: spell copyindent autoindent
-->
