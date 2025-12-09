n = 30
k = 3
N = n*k
#
import math, array, time
import network, socket
import json, os
import machine

#socket = socketpool.SocketPool(wifi.radio).socket()
def send(msg):
 print(msg)
 return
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
 global sig
 #
 def read_adc(fs):
  global sig, adc, c
  c = 0
  sig = []
  adc = machine.ADC(0)
  tim = machine.Timer()
  #
  def tmr_callback(timer_two):
#   global sig, adc, c
#   if c < N:
#    sig.append(adc.read_u16())
#   else:
#    timer_two.deinit()
#   c = c+1
   print("xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
  #
  tim.init(freq=fs, mode=machine.Timer.PERIODIC, callback=tmr_callback)
  while c < N:
   time.sleep(0.1)
 #
 print("ttt ", freq, "!!!")
 read_adc(fs=(freq*n))
 #
 sigNorm = []
 for i in range(N):
  sigNorm.append(sig[i]/4096)
 #
 res_sin = 0
 for i in range(N):
  res_sin = res_sin +sigNorm[i]*sin[i]
 res_cos = 0
 for i in range(N):
  res_cos = res_cos +sigNorm[i]*cos[i]
 #
 return math.sqrt(pow(res_sin,2) +pow(res_cos,2))

time.sleep(3)
send("calib_amb start\n")
get_magn(11900)
print("eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee")
while True:
 for f in range(10000,17000,1000):
  get_magn(f)
  time.sleep(0.3)
try:
 calib_amb=json.load(open("calib_amb.json", 'r'))
except:
 calib_amb={}
 for i in range(3):
  for f in range(10000,17000,1000):
   res = get_magn(f)
   try:
    calib_amb[str(f)] = max(res,calib_amb[f])
   except:
    calib_amb[str(f)] = res
 json.dump(calib_amb, open("calib_amb.json", 'w'))
 os.sync()
storage.remount("/", readonly=True)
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
# socket.close()
 #
 time.sleep(30)
# vim: foldenable foldmethod=indent shiftwidth=1 foldlevel=0 copyindent autoindent
