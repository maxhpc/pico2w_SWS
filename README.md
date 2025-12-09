#
# Maxhpc Sonic Water-sensor (AI-free version)

This water sensor is implemented out of:

a. hardware: Raspberry pico 2w microcontroller, PCB microphone with amplifier and 4xAA battery box.
b. software: micropython/circuitpython SDK's code.

##
## Pico's internal storage
By its nature pico's 2w internal storage works in two modes:

1) Firmware update mode (power-up BOOTSEL button pressed), accessible only via USB as a mass-storage device. In this mode copying \*.uf2 to device immediately updates the firmware.
2) Mass-storage mode (power-up no buttons pressed), for storing micropython/circuitpython code, etc. In this mode the storage accessible both via USB and from inside of device. But can be writable from only one side, depending on boot.py (circuitpython firmware), with this code inserted:  
`storage.remount("/", readonly=False)` -- internal storage will be writable from inside and read-only via USB.

##
## Software aspect
As it was already mentioned the software of the Sensor is based on Adafruit's circuitpython code. In order to store calibration data the internal storage mounts writable for internal use during boot-up, thereby it won't be write accessible via USB mass-storage.

For the sake of manipulating files on the internal storage it is necessary to use on the host machine python's Adafruit MicroPython tool -- ampy.

For the proper operation latest circuitpython firmware from [here](https://circuitpython.org/board/raspberry_pi_pico2_w) has to be flashed. The internal storage must contain following files in the root location from this repository:
```
storage/boot.py -- boot-up initialization
storage/code.py -- main circuitpython's code
storage/settings.toml -- settings
```
However ampy tool has quite explicit help info, here is some guide how to use it:
```
ampy -p /dev/ttyACMx put <local file>                 -- write/overwrite file to internal storage
ampy -p /dev/ttyACMx get <remote file> > <local file> -- retrieve file from internal storage
ampy -p /dev/ttyACMx rm <remote file>                 -- remove file from internal storage
```

##
## Sensor's operating principle
The operating principle of the Sensor is based on continuous scanning of the desired number of frequency domains and matching their magnitudes with calibrated ambient values. And if magnitude exceeds ambient value it triggers criteria of water flow (leakage). The main principle best described [here](https://arxiv.org/html/2501.11151v1).


##
## Calibration
During first boot-up or if there is no file ***calib_amb.json*** in the internal storage root location, the Sensor will perform ambient noise calibration.

##
## Normal operation boot-up procedure
1) a. Sensor tries to read ambient noise calibration data from ***calib_amb.json***
   b. If ***calib_amb.json*** read fails the Sensor performs ambient noise calibration and creates/rewrites ***calib_amb.json***
2) Sensor goes to continuous loop for scanning frequency magnitudes, once it triggers water flow/leakage it connects to wifi using _wifi_ssid_ and _wifi_pass_ credentials from ***settings.toml***, and then connects via TCP to _tcp_host_:_tcp_port_ given in ***settings.toml***, and sends some text strings with debug readings info.

<!--
vim: spell copyindent autoindent
-->
