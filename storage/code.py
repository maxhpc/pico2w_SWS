n = 30
k = 3
N = n*k
#
import board, analogbufio, digitalio
import math, array, time, ulab
import os, wifi, socketpool
import json, os
import microcontroller

#microcontroller.cpu.frequency = 133_000_000

led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

socket = socketpool.SocketPool(wifi.radio).socket()
def send(msg):
 try:
  socket.sendall(msg)
 except:
  while True:
   try:
    wifi.radio.enabled=True
    wifi.radio.connect(os.getenv("wifi_ssid"),os.getenv("wifi_pass"))
    socket = socketpool.SocketPool(wifi.radio).socket()
    socket.connect((os.getenv("tcp_host"),os.getenv("tcp_port")))
    socket.sendall(msg)
    break
   except: pass
   time.sleep(1)
 time.sleep(0.1)

sin = [math.sin((2*math.pi*k)*i/N) for i in range(N)]
cos = [math.cos((2*math.pi*k)*i/N) for i in range(N)]

def get_magn(freq):
 sig = array.array("H", [0]*N)
 adc = analogbufio.BufferedIn(board.A0, sample_rate=freq*n)
 adc.readinto(sig)
 #
 sigNorm = ulab.numpy.ndarray([0.0]*N)
 for i in range(N):
  sigNorm[i] = sig[i]/65535
 #
 res_sin = 0
 for i in range(N):
  res_sin = res_sin +sigNorm[i]*sin[i]
 res_cos = 0
 for i in range(N):
  res_cos = res_cos +sigNorm[i]*cos[i]
 #
 adc.deinit()
 #
 return math.sqrt(pow(res_sin,2) +pow(res_cos,2))

send("calib_amb start\n")
try:
 calib_amb=json.load(open("calib_amb.json", 'r'))
except:
 calib_amb={}
 for i in range(100):
  for f in range(10000,17000,1000):
   res = get_magn(f)
   try:
    calib_amb[str(f)] = max(res,calib_amb[f])
   except:
    calib_amb[str(f)] = res
 json.dump(calib_amb, open("calib_amb.json", 'w'))
 os.sync()
send("calib_amb finish\n")

flow = 0;
while True:
 delta = 0
 for i in range(10):
  for f in range(10000,17000,1000):
   res = get_magn(f)
   trig_res = res - (2.5)*calib_amb[str(f)];
   if trig_res > 0:
    delta = delta +trig_res
 flow = flow +delta
 send("Iterration delta="+str(delta)+"; Total flow: "+str(flow)+"\n")
 print(delta, flow)
 socket.close()
 wifi.radio.enabled=False
 #
 time.sleep(30)
 #wup_alarm = alarm.time.TimeAlarm(monotonic_time=(time.monotonic() +10))
 #alarm.light_sleep_until_alarms(wup_alarm)
# vim: foldenable foldmethod=indent shiftwidth=1 foldlevel=0 copyindent autoindent
