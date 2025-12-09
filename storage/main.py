n = 30
k = 3
N = n*k
#
import math, array, time, uctypes
import network, socket
import json, os
import machine
#
#
with open("settings.json", 'r') as settings_fd:
 settings=json.load(settings_fd)
#
#
try:
 with open("cnxt.json", 'r') as cnxt_fd:
  try:
   cnxt=json.load(cnxt_fd)
  except:
   cnxt={}
except:
 cnxt={}
#
#
wlan=network.WLAN(network.WLAN.IF_STA)
def wifi_connect():
 global wlan
 #
 led=machine.Pin("LED", machine.Pin.OUT)
 led.on()
 #
 while True:
  if wlan.isconnected():
   break
  wlan.config(security=network.WLAN.SEC_WPA_WPA2, pm=network.WLAN.PM_NONE)
  wlan.active(False)
  wlan.deinit()
  wlan.active(True)
  while True:
   try:
    wlan.connect(settings["wifi_ssid"],settings["wifi_pass"])
    break
   except:
    time.sleep(1)
  for I in range(10):
   if wlan.isconnected():
    break
   time.sleep(1)
 #
 led.off()
 #
#
#
#sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
def send(msg):
 global sock
 while True:
  try:
   #sock.sendall(msg)
   sock.sendto(msg, socket.getaddrinfo(settings["udp_host"], settings["udp_port"])[0][-1])
   time.sleep(0.3)
   break
  except:
   time.sleep(1)
   while True:
    try:
     wifi_connect()
     #sock.connect(socket.getaddrinfo(settings["tcp_host"], settings["tcp_port"])[0][-1])
     break
    except:
     time.sleep(1)
#
#
def wifi_disconnect():
 sock.close()
 wlan.disconnect()
 wlan.active(False)
 wlan.deinit()
#
#
sin = [math.sin((2*math.pi*k)*i/N) for i in range(N)]
cos = [math.cos((2*math.pi*k)*i/N) for i in range(N)]

def get_magn(f):
 #
 #
 def read_adc(fs, to_buf):
  #
  # Init DMA
  dma=rp2.DMA()
  dma.config(read=0x400A000C, write=uctypes.addressof(to_buf), count=len(to_buf), ctrl=dma.pack_ctrl(size=1,inc_read=False, treq_sel=48), trigger=True)
  #
  # Init ADC
  machine.mem8[0x400A0000]=0x00                         # Disable ADC
  machine.mem32[0x400A0008]=(0b1<<0)|(0b1<<3)|(0x1<<24) # FCS.EN, FCS.DREQ_EN, FCS.THRESH
  machine.mem32[0x400A0010]=(int(48e6/fs)<<8)           # DIV.INT
  machine.mem32[0x400A0000]=(0b1<<0)|(0b1<<3)           # CS.EN, CS.START_MANY
  #
  while dma.active():
   time.sleep(0.01)
  #
  # Close ADC, DMA
  machine.mem8[0x400A0000]=0x00
  dma.close()
 #
 #
 sig = array.array("H", [0]*N)
 read_adc(fs=(f*n), to_buf=sig)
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

send("calib_amb start\n")
try:
 with open("calib_amb.json", 'r') as calib_amb_fd:
  calib_amb=json.load(calib_amb_fd)
except:
 calib_amb={}
 for i in range(100):
  for f in range(10000,17000,1000):
   res = get_magn(f)
   try:
    calib_amb[str(f)] = max(res,calib_amb[str(f)])
   except:
    calib_amb[str(f)] = res
 with open("calib_amb.json", 'w') as calib_amb_fd:
  json.dump(calib_amb, calib_amb_fd)
send("calib_amb finish\n")

while True:
 delta = 0
 for i in range(10):
  for f in range(10000,17000,1000):
   res = get_magn(f)
   trig_res = res - (2.5)*calib_amb[str(f)];
   if trig_res > 0:
    delta = delta +trig_res
 try:
  cnxt["flow"] = cnxt["flow"] +delta
 except:
  cnxt["flow"] = delta
 send("Iterration delta="+str(delta)+"; Total flow: "+str(cnxt["flow"])+"\n")
 #
 wifi_disconnect()
 #
 #
 with open("cnxt.json", 'w') as cnxt_fd:
  json.dump(cnxt, cnxt_fd)
 os.sync()
 time.sleep(0.5)
 #
 #
 machine.deepsleep(settings["sleep_sec"]*1000)
# time.sleep(settings["sleep_sec"])
# vim: foldenable foldmethod=indent shiftwidth=1 foldlevel=0 copyindent autoindent
