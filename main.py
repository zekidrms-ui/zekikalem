# -*- coding: utf-8 -*-
# ZEKİ KALEM - HTML sürümü (Android WebView)
import os, json, time, base64
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.utils import platform

KAYIT_KLASORU = "/storage/emulated/0/Pictures/ZekiKalem"
HTML_B64 = """
PCFkb2N0eXBlIGh0bWw+CjxodG1sIGxhbmc9InRyIj4KPGhlYWQ+CjxtZXRhIGNoYXJzZXQ9InV0
Zi04Ij4KPG1ldGEgbmFtZT0idmlld3BvcnQiIGNvbnRlbnQ9IndpZHRoPWRldmljZS13aWR0aCxp
bml0aWFsLXNjYWxlPTEsbWF4aW11bS1zY2FsZT0xLHVzZXItc2NhbGFibGU9bm8sdmlld3BvcnQt
Zml0PWNvdmVyIj4KPHRpdGxlPlpla2kgS2FsZW08L3RpdGxlPgo8c2NyaXB0IHNyYz0iaHR0cHM6
Ly9jZG5qcy5jbG91ZGZsYXJlLmNvbS9hamF4L2xpYnMvcGRmLmpzLzMuMTEuMTc0L3BkZi5taW4u
anMiPjwvc2NyaXB0Pgo8c3R5bGU+Cjpyb290e2NvbG9yLXNjaGVtZTpsaWdodDstLXplbWluOiNl
OWViZTY7LS1wYW5lbDojZmZmOy0teWF6aTojMmIzMDNiOy0tY2VyY2V2ZTojZTg3NjFjOy0tc2Vj
OiNjZmUwZmZ9Cmh0bWwsYm9keXttYXJnaW46MDtoZWlnaHQ6MTAwJTtvdmVyZmxvdzpoaWRkZW47
YmFja2dyb3VuZDp2YXIoLS16ZW1pbik7Y29sb3I6dmFyKC0teWF6aSk7Zm9udDoxNXB4IHN5c3Rl
bS11aSxzYW5zLXNlcmlmfQojY3twb3NpdGlvbjpmaXhlZDtpbnNldDowO3dpZHRoOjEwMCU7aGVp
Z2h0OjEwMCU7dG91Y2gtYWN0aW9uOm5vbmV9Ci5we3Bvc2l0aW9uOmZpeGVkO2JhY2tncm91bmQ6
dmFyKC0tcGFuZWwpO2JvcmRlcjoycHggc29saWQgdmFyKC0tY2VyY2V2ZSk7Ym9yZGVyLXJhZGl1
czoxMnB4O3BhZGRpbmc6NnB4fQojYXJhY3tsZWZ0OjhweDt0b3A6Y2FsYyg4cHggKyBlbnYoc2Fm
ZS1hcmVhLWluc2V0LXRvcCkpO2Rpc3BsYXk6Z3JpZDtncmlkLXRlbXBsYXRlLWNvbHVtbnM6NDRw
eCA0NHB4O2dhcDo0cHh9CiNhcmFjIGJ7Z3JpZC1jb2x1bW46MS8zO3RleHQtYWxpZ246Y2VudGVy
O2ZvbnQtc2l6ZToxM3B4fQpidXR0b257aGVpZ2h0OjQ0cHg7bWluLXdpZHRoOjQ0cHg7Ym9yZGVy
OjFweCBzb2xpZCAjODg4Njtib3JkZXItcmFkaXVzOjhweDtiYWNrZ3JvdW5kOnRyYW5zcGFyZW50
O2NvbG9yOmluaGVyaXQ7Zm9udC1zaXplOjIwcHh9CmJ1dHRvbi5vbntiYWNrZ3JvdW5kOnZhcigt
LXNlYyl9CiNhbHR7bGVmdDo4cHg7cmlnaHQ6OHB4O2JvdHRvbTpjYWxjKDhweCArIGVudihzYWZl
LWFyZWEtaW5zZXQtYm90dG9tKSk7ZGlzcGxheTpmbGV4O2dhcDo4cHg7YWxpZ24taXRlbXM6Y2Vu
dGVyO2p1c3RpZnktY29udGVudDpjZW50ZXI7ZmxleC13cmFwOndyYXB9CiNzYXlmYVtoaWRkZW5d
LCNhbHQ6aGFzKCNzYXlmYVtoaWRkZW5dKTpoYXMoI2JpbGdpOmVtcHR5KXtkaXNwbGF5Om5vbmV9
CiNtZW51e2xlZnQ6MTI4cHg7dG9wOmNhbGMoOHB4ICsgZW52KHNhZmUtYXJlYS1pbnNldC10b3Ap
KTt3aWR0aDptaW4oMjI4cHgsY2FsYygxMDB2dyAtIDE0OHB4KSk7ZGlzcGxheTpmbGV4O2ZsZXgt
ZGlyZWN0aW9uOmNvbHVtbjtnYXA6NnB4O2ZvbnQtc2l6ZToxM3B4fQojbWVudVtoaWRkZW5de2Rp
c3BsYXk6bm9uZX0KLnNpcmF7ZGlzcGxheTpmbGV4O2dhcDo0cHg7YWxpZ24taXRlbXM6Y2VudGVy
fQouc2lyYT5idXR0b257ZmxleDoxO2hlaWdodDozNHB4O21pbi13aWR0aDowO3BhZGRpbmc6MDtm
b250LXNpemU6MTJweH0KLnJlbmtsZXJ7ZGlzcGxheTpncmlkO2dyaWQtdGVtcGxhdGUtY29sdW1u
czpyZXBlYXQoOCwxZnIpO2dhcDozcHh9Ci5yZW5rbGVyIGJ1dHRvbntoZWlnaHQ6YXV0bzttaW4t
d2lkdGg6MDthc3BlY3QtcmF0aW86MTtib3JkZXItcmFkaXVzOjUwJTtwYWRkaW5nOjB9Ci5yZW5r
bGVyIGJ1dHRvbi5vbntvdXRsaW5lOjNweCBzb2xpZCAjMmY3ZGUxfQouc2lyYSBpbnB1dHtmbGV4
OjE7bWluLXdpZHRoOjB9CiNvbntiYWNrZ3JvdW5kOiNlZWU7Ym9yZGVyLXJhZGl1czo2cHh9CiNh
cmFjICNtaW5pe2dyaWQtY29sdW1uOjEvMztoZWlnaHQ6MzBweDtib3JkZXI6MDtwYWRkaW5nOjA7
Zm9udC1zaXplOjEzcHg7Zm9udC13ZWlnaHQ6Ym9sZH0KI2FyYWMubWluaXtncmlkLXRlbXBsYXRl
LWNvbHVtbnM6NDRweH0KI2FyYWMubWluaSAjbWluaXtncmlkLWNvbHVtbjoxO2hlaWdodDo0NHB4
O2ZvbnQtc2l6ZToyMHB4fQojYXJhYy5taW5pPjpub3QoI21pbmkpe2Rpc3BsYXk6bm9uZX0KPC9z
dHlsZT4KPC9oZWFkPgo8Ym9keT4KPGNhbnZhcyBpZD0iYyI+PC9jYW52YXM+CjxkaXYgaWQ9ImFy
YWMiIGNsYXNzPSJwIj4KPGJ1dHRvbiBpZD0ibWluaSIgYXJpYS1sYWJlbD0iQmFyxLEga8O8w6fD
vGx0IHZleWEgYcOnIj56ZWtpIEthbGVtIOKWtDwvYnV0dG9uPgo8YnV0dG9uIGRhdGEtdD0iZWwi
IHRpdGxlPSJCw7x5w7x0IHZlIGtheWTEsXIiPuKepDwvYnV0dG9uPgo8YnV0dG9uIGRhdGEtdD0i
a2FsZW0iIHRpdGxlPSJLYWxlbSI+4pyP77iPPC9idXR0b24+CjxidXR0b24gZGF0YS10PSJzaWxn
aSIgdGl0bGU9IlNpbGdpIj7wn6e9PC9idXR0b24+CjxidXR0b24gZGF0YS10PSJzZWtpbCIgdGl0
bGU9IsWeZWtpbCI+4qybPC9idXR0b24+CjxidXR0b24gaWQ9ImdlcmkiIHRpdGxlPSJHZXJpIGFs
Ij7ihrY8L2J1dHRvbj4KPGJ1dHRvbiBpZD0ic2lsIiB0aXRsZT0iVGVtaXpsZSI+8J+Xke+4jzwv
YnV0dG9uPgo8YnV0dG9uIGlkPSJhYyIgdGl0bGU9IlJlc2ltIHZleWEgUERGIGHDpyI+8J+Tgjwv
YnV0dG9uPgo8YnV0dG9uIGlkPSJrYXlkZXQiIHRpdGxlPSJLYXlkZXQiPvCfkr48L2J1dHRvbj4K
PGJ1dHRvbiBpZD0iYXlhciIgdGl0bGU9IkF5YXIiPuKame+4jzwvYnV0dG9uPgo8YnV0dG9uIGlk
PSJjaWsiIHRpdGxlPSLDh8Sxa8SxxZ8iIGFyaWEtbGFiZWw9IsOHxLFrxLHFnyIgc3R5bGU9ImNv
bG9yOiNjMDIzMWMiPuKcljwvYnV0dG9uPgo8YnV0dG9uIGlkPSJ1c3QiIHN0eWxlPSJncmlkLWNv
bHVtbjoxLzM7Zm9udC1zaXplOjE0cHgiPvCfjJAgSGVyIHllcmRlPC9idXR0b24+CjwvZGl2Pgo8
ZGl2IGlkPSJhbHQiIGNsYXNzPSJwIj4KPHNwYW4gaWQ9InNheWZhIiBoaWRkZW4+PGJ1dHRvbiBp
ZD0ib25jZSI+4oC5PC9idXR0b24+IDxzcGFuIGlkPSJubyI+PC9zcGFuPiA8YnV0dG9uIGlkPSJz
b25yYSI+4oC6PC9idXR0b24+PC9zcGFuPgo8c3BhbiBpZD0iYmlsZ2kiPjwvc3Bhbj4KPC9kaXY+
CjxkaXYgaWQ9Im1lbnUiIGNsYXNzPSJwIiBoaWRkZW4+PC9kaXY+CjxpbnB1dCB0eXBlPSJmaWxl
IiBpZD0iZG9zeWEiIGFjY2VwdD0iaW1hZ2UvKixhcHBsaWNhdGlvbi9wZGYiIGhpZGRlbj4KPHNj
cmlwdD4KY29uc3QgJD1pZD0+ZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoaWQpLCBjPSQoJ2MnKSwg
Zz1jLmdldENvbnRleHQoJzJkJyk7CmNvbnN0IGluaz1kb2N1bWVudC5jcmVhdGVFbGVtZW50KCdj
YW52YXMnKSwgaWc9aW5rLmdldENvbnRleHQoJzJkJyk7CmxldCBhcmFjPSdrYWxlbScsIHNheWZh
PW51bGwsIEc9e3M6MSx4OjAseTowfSwgY2l6Z2lsZXI9W10sIGdlY21pcz1bXSwgc2F5ZmFsYXI9
e30sIHBkZj1udWxsLCBuPTEsIHNpbWRpa2k9bnVsbDsKY29uc3QgcGFybWFrPW5ldyBNYXAoKTsK
CmNvbnN0IFJFTks9WycjZDkxYTFhJywnIzFhNGRkOScsJyMxYThjMzMnLCcjZmY4YzAwJywnIzAw
MDAwMCcsJyNmZmZmZmYnLCcjOTkzM2NjJywnI2ZmZTYxYSddOwpjb25zdCBBUkFMSUs9e2thbGVt
OlsxLDE0XSxkb2xtYTpbMiwxNl0sZm9zZm9yOlszLDMwXSxzaWxnaTpbOCw5MF19Owpjb25zdCBB
PXtrYWxlbTp7YjozLHI6UkVOS1s0XX0sZG9sbWE6e2I6NSxyOlJFTktbMV0sYWNpOjQ1fSxmb3Nm
b3I6e2I6OCxyOlJFTktbN119LHNpbGdpOntiOjI4fX07CmxldCB1Yz0na2FsZW0nLCBzZWtpbD0n
Y2l6Z2knLCB0YWh0YT0nI2ZmZmZmZicsIGFjaWs9bnVsbCwgYm9zU2F5ZmE9ZmFsc2U7CmNvbnN0
IGR1Zz0obWV0aW4sc2VjaWxpLHZlcmkpPT5gPGJ1dHRvbiAke3Zlcml9IGNsYXNzPSIke3NlY2ls
aT8nb24nOicnfSI+JHttZXRpbn08L2J1dHRvbj5gOwpmdW5jdGlvbiBtZW51KGFkKXsKICBhY2lr
PWFkOyBjb25zdCBtPSQoJ21lbnUnKTsgbS5oaWRkZW49IWFkOyBpZighYWQpcmV0dXJuOwogIGxl
dCBoPScnOwogIGNvbnN0IGFuYWh0YXI9YWQ9PT0na2FsZW0nP3VjOmFkPT09J3NpbGdpJz8nc2ls
Z2knOm51bGw7CiAgaWYoYWQ9PT0na2FsZW0nKSBoKz0nPGRpdiBjbGFzcz0ic2lyYSI+JytbWydr
YWxlbScsJ0tlw6dlbGknXSxbJ2RvbG1hJywnRG9sbWEnXSxbJ2Zvc2ZvcicsJ0Zvc2Zvcmx1J11d
Lm1hcCgoW2ssdF0pPT5kdWcodCxrPT09dWMsYGRhdGEtdWM9IiR7a30iYCkpLmpvaW4oJycpKyc8
L2Rpdj4nCiAgICArJzxkaXYgY2xhc3M9InJlbmtsZXIiPicrUkVOSy5tYXAocj0+ZHVnKCcnLHI9
PT1BW3VjXS5yLGBkYXRhLXI9IiR7cn0iIHN0eWxlPSJiYWNrZ3JvdW5kOiR7cn0iIGFyaWEtbGFi
ZWw9IlJlbmsiYCkpLmpvaW4oJycpKyc8L2Rpdj4nOwogIGlmKGFuYWh0YXIpewogICAgY29uc3Qg
bz1BW2FuYWh0YXJdLFtheixjb2tdPUFSQUxJS1thbmFodGFyXTsKICAgIGgrPWA8ZGl2IGNsYXNz
PSJzaXJhIj48c3BhbiBpZD0iZGVnZXIiPiR7by5ifTwvc3Bhbj48aW5wdXQgaWQ9ImJveSIgdHlw
ZT0icmFuZ2UiIG1pbj0iJHthen0iIG1heD0iJHtjb2t9IiB2YWx1ZT0iJHtvLmJ9IiBhcmlhLWxh
YmVsPSJLYWzEsW5sxLFrIj48Y2FudmFzIGlkPSJvbiIgd2lkdGg9Ijg4IiBoZWlnaHQ9IjY4IiBz
dHlsZT0id2lkdGg6NDRweDtoZWlnaHQ6MzRweCI+PC9jYW52YXM+PC9kaXY+YDsKICAgIGlmKGFu
YWh0YXI9PT0nZG9sbWEnKSBoKz1gPGRpdiBjbGFzcz0ic2lyYSI+PHNwYW4gaWQ9ImFjaW0iPkHD
p8SxOiAke28uYWNpfcKwPC9zcGFuPjxpbnB1dCBpZD0iYWNpIiB0eXBlPSJyYW5nZSIgbWluPSIw
IiBtYXg9IjE4MCIgdmFsdWU9IiR7by5hY2l9Ij48L2Rpdj5gOwogIH0KICBpZihhZD09PSdzZWtp
bCcpIGgrPSc8ZGl2IGNsYXNzPSJzaXJhIj4nK1tbJ2NpemdpJywn4pWxJ10sWydvaycsJ+KGlydd
LFsna3V0dScsJ+KWrSddLFsnb3ZhbCcsJ+KXryddXS5tYXAoKFtrLHRdKT0+ZHVnKHQsaz09PXNl
a2lsLGBkYXRhLXM9IiR7a30iYCkpLmpvaW4oJycpKyc8L2Rpdj48c21hbGw+UmVuayB2ZSBrYWzE
sW5sxLFrOiBLZcOnZWxpIGthbGVtPC9zbWFsbD4nOwogIGlmKGFkPT09J2F5YXInKSBoKz0nPHNt
YWxsPlRhaHRhIHJlbmdpPC9zbWFsbD48ZGl2IGNsYXNzPSJzaXJhIj4nK1tbJyNmZmZmZmYnLCdC
ZXlheiddLFsnIzBkMGQwZCcsJ1NpeWFoJ10sWycjMTQ0ZDMzJywnWWXFn2lsJ11dLm1hcCgoW3Is
dF0pPT5kdWcodCxyPT09dGFodGEsYGRhdGEtdGg9IiR7cn0iYCkpLmpvaW4oJycpKyc8L2Rpdj48
ZGl2IGNsYXNzPSJzaXJhIj48YnV0dG9uIGRhdGEtYm9zPSIxIj5Cb8WfIHRhaHRhIGHDpzwvYnV0
dG9uPjwvZGl2PjxzbWFsbD5IYWtrxLFuZGE8L3NtYWxsPjxkaXYgc3R5bGU9InRleHQtYWxpZ246
Y2VudGVyIj5aZWtpIER1cm11xZ88YnI+dmVyLiAyNi4yNy4wMTwvZGl2Pic7CiAgbS5pbm5lckhU
TUw9aDsgb25pemxlKCk7Cn0KZnVuY3Rpb24gb25pemxlKCl7CiAgY29uc3Qgaz0kKCdvbicpOyBp
ZighaylyZXR1cm47CiAgY29uc3QgYWQ9YWNpaz09PSdzaWxnaSc/J3NpbGdpJzp1Yywgbz1BW2Fk
XSwgeD1rLmdldENvbnRleHQoJzJkJyk7CiAgeC5jbGVhclJlY3QoMCwwLDg4LDY4KTsgeC5maWxs
U3R5bGU9eC5zdHJva2VTdHlsZT1vLnJ8fCcjZmZmJzsKICBpZihhZD09PSdzaWxnaScpeyB4LmJl
Z2luUGF0aCgpOyB4LmFyYyg0NCwzNCxNYXRoLm1pbihvLmIsMzIpLDAsNyk7IHguZmlsbCgpOyB4
LnN0cm9rZVN0eWxlPScjODg4JzsgeC5zdHJva2UoKTsgcmV0dXJuOyB9CiAgaWYoYWQ9PT0nZG9s
bWEnKXsgY29uc3QgdT1vLmFjaSpNYXRoLlBJLzE4MDsgZG9sZ3UoeCxbMTYsMzRdLFs3MiwzNF0s
by5iKjIqTWF0aC5jb3ModSksLW8uYioyKk1hdGguc2luKHUpKTsgcmV0dXJuOyB9CiAgeC5nbG9i
YWxBbHBoYT1hZD09PSdmb3Nmb3InPy4zNToxOyB4LmxpbmVXaWR0aD1NYXRoLm1pbihvLmIqNCw2
Nik7IHgubGluZUNhcD1hZD09PSdmb3Nmb3InPydidXR0Jzoncm91bmQnOwogIHguYmVnaW5QYXRo
KCk7IHgubW92ZVRvKDE2LDM0KTsgeC5saW5lVG8oNzIsMzQpOyB4LnN0cm9rZSgpOyB4Lmdsb2Jh
bEFscGhhPTE7Cn0KZnVuY3Rpb24gZG9sZ3UoeCxhLGIsbngsbnkpewogIHguYmVnaW5QYXRoKCk7
IHgubW92ZVRvKGFbMF0tbngsYVsxXS1ueSk7IHgubGluZVRvKGFbMF0rbngsYVsxXStueSk7IHgu
bGluZVRvKGJbMF0rbngsYlsxXStueSk7IHgubGluZVRvKGJbMF0tbngsYlsxXS1ueSk7IHguZmls
bCgpOwp9CiQoJ21lbnUnKS5vbmNsaWNrPWU9PnsKICBjb25zdCBkPWUudGFyZ2V0LmRhdGFzZXQ7
CiAgaWYoZC51Yyl1Yz1kLnVjOyBlbHNlIGlmKGQucilBW3VjXS5yPWQucjsgZWxzZSBpZihkLnMp
c2VraWw9ZC5zOwogIGVsc2UgaWYoZC5ib3MpeyBib3NUYWh0YSgpOyByZXR1cm47IH0KICBlbHNl
IGlmKGQudGgpeyB0YWh0YT1kLnRoOyBjLnN0eWxlLmJhY2tncm91bmQ9dGFodGE7IGlmKGJvc1Nh
eWZhKXtjb25zdCB4PXNheWZhLmdldENvbnRleHQoJzJkJyk7eC5maWxsU3R5bGU9dGFodGE7eC5m
aWxsUmVjdCgwLDAsc2F5ZmEud2lkdGgsc2F5ZmEuaGVpZ2h0KTtnb3N0ZXIoKTt9IH0KICBlbHNl
IHJldHVybjsKICBtZW51KGFjaWspOwp9OwokKCdtZW51Jykub25pbnB1dD1lPT57CiAgY29uc3Qg
bz1BW2FjaWs9PT0nc2lsZ2knPydzaWxnaSc6dWNdOwogIGlmKGUudGFyZ2V0LmlkPT09J2JveScp
e28uYj0rZS50YXJnZXQudmFsdWU7JCgnZGVnZXInKS50ZXh0Q29udGVudD1vLmI7fQogIGVsc2V7
by5hY2k9K2UudGFyZ2V0LnZhbHVlOyQoJ2FjaW0nKS50ZXh0Q29udGVudD0nQcOnxLE6ICcrby5h
Y2krJ8KwJzt9CiAgb25pemxlKCk7Cn07CmZ1bmN0aW9uIGJvc1RhaHRhKCl7CiAgaWYoY2l6Z2ls
ZXIubGVuZ3RoJiYhY29uZmlybSgnS2F5ZGVkaWxtZW1pxZ8geWF6xLFsYXIgc2lsaW5zaW4gbWk/
JykpcmV0dXJuOwogIHBkZj1udWxsOyBjaXpnaWxlcj1bXTsgZ2VjbWlzPVtdOyBzYXlmYWxhcj17
fTsgJCgnc2F5ZmEnKS5oaWRkZW49dHJ1ZTsgJCgnYmlsZ2knKS50ZXh0Q29udGVudD0nJzsgYm9z
KCk7IG1lbnUobnVsbCk7IHNlYygna2FsZW0nKTsKfQpmdW5jdGlvbiB5ZW5pU2F5ZmEoaW1nLHcs
aCl7CiAgc2F5ZmE9aW1nOyBpbmsud2lkdGg9dzsgaW5rLmhlaWdodD1oOwogIGNvbnN0IHM9TWF0
aC5taW4oaW5uZXJXaWR0aC93LGlubmVySGVpZ2h0L2gpOwogIEc9e3MseDooaW5uZXJXaWR0aC13
KnMpLzIseTooaW5uZXJIZWlnaHQtaCpzKS8yfTsKICBtdXJla2tlcCgpOyAKfQpmdW5jdGlvbiBi
b3MoKXsKICBjb25zdCBrPWRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoJ2NhbnZhcycpOyBrLndpZHRo
PWlubmVyV2lkdGgqMjsgay5oZWlnaHQ9aW5uZXJIZWlnaHQqMjsKICBjb25zdCB4PWsuZ2V0Q29u
dGV4dCgnMmQnKTsgeC5maWxsU3R5bGU9dGFodGE7IHguZmlsbFJlY3QoMCwwLGsud2lkdGgsay5o
ZWlnaHQpOwogIHllbmlTYXlmYShrLGsud2lkdGgsay5oZWlnaHQpOyBib3NTYXlmYT10cnVlOwp9
CmZ1bmN0aW9uIGNpeihvKXsKICBpZy5nbG9iYWxDb21wb3NpdGVPcGVyYXRpb249by50PT09J3Np
bGdpJz8nZGVzdGluYXRpb24tb3V0Jzonc291cmNlLW92ZXInOwogIGlnLnN0cm9rZVN0eWxlPWln
LmZpbGxTdHlsZT1vLnI7IGlnLmxpbmVXaWR0aD1vLncqMjsgaWcubGluZUNhcD1pZy5saW5lSm9p
bj0ncm91bmQnOwogIGlmKG8udD09PSdkb2xtYScpewogICAgY29uc3QgdT1vLmFjaSpNYXRoLlBJ
LzE4MDsKICAgIGZvcihsZXQgaT0xO2k8by5wLmxlbmd0aDtpKyspZG9sZ3UoaWcsby5wW2ktMV0s
by5wW2ldLG8udypNYXRoLmNvcyh1KSwtby53Kk1hdGguc2luKHUpKTsKICAgIHJldHVybjsKICB9
CiAgaWcuZ2xvYmFsQWxwaGE9by50PT09J2Zvc2Zvcic/LjM1OjE7IGlmKG8udD09PSdmb3Nmb3In
KXtpZy5saW5lQ2FwPSdidXR0JztpZy5saW5lSm9pbj0nYmV2ZWwnO30KICBjb25zdCBhPW8ucFsw
XSwgYj1vLnBbby5wLmxlbmd0aC0xXTsKICBpZy5iZWdpblBhdGgoKTsKICBpZihvLnQhPT0nc2Vr
aWwnKXsgaWcubW92ZVRvKC4uLmEpOyBvLnAuZm9yRWFjaChxPT5pZy5saW5lVG8oLi4ucSkpOyB9
CiAgZWxzZSBpZihvLms9PT0na3V0dScpIGlnLnJlY3QoYVswXSxhWzFdLGJbMF0tYVswXSxiWzFd
LWFbMV0pOwogIGVsc2UgaWYoby5rPT09J292YWwnKSBpZy5lbGxpcHNlKChhWzBdK2JbMF0pLzIs
KGFbMV0rYlsxXSkvMixNYXRoLmFicyhiWzBdLWFbMF0pLzIsTWF0aC5hYnMoYlsxXS1hWzFdKS8y
LDAsMCw3KTsKICBlbHNlewogICAgaWcubW92ZVRvKC4uLmEpOyBpZy5saW5lVG8oLi4uYik7CiAg
ICBpZihvLms9PT0nb2snKXsKICAgICAgY29uc3QgdT1NYXRoLmF0YW4yKGJbMV0tYVsxXSxiWzBd
LWFbMF0pLCBsPW8udyo1OwogICAgICBmb3IoY29uc3QgZCBvZiBbMi42LC0yLjZdKXsgaWcubW92
ZVRvKC4uLmIpOyBpZy5saW5lVG8oYlswXStsKk1hdGguY29zKHUrZCksYlsxXStsKk1hdGguc2lu
KHUrZCkpOyB9CiAgICB9CiAgfQogIGlnLnN0cm9rZSgpOyBpZy5nbG9iYWxBbHBoYT0xOwp9CmZ1
bmN0aW9uIG11cmVra2VwKCl7IGlnLmNsZWFyUmVjdCgwLDAsaW5rLndpZHRoLGluay5oZWlnaHQp
OyBjaXpnaWxlci5mb3JFYWNoKGNpeik7IGdvc3RlcigpOyB9CmZ1bmN0aW9uIGdvc3Rlcigpewog
IGNvbnN0IGQ9ZGV2aWNlUGl4ZWxSYXRpb3x8MTsKICBpZihjLndpZHRoIT09TWF0aC5yb3VuZChp
bm5lcldpZHRoKmQpfHxjLmhlaWdodCE9PU1hdGgucm91bmQoaW5uZXJIZWlnaHQqZCkpe2Mud2lk
dGg9aW5uZXJXaWR0aCpkO2MuaGVpZ2h0PWlubmVySGVpZ2h0KmQ7fQogIGcuc2V0VHJhbnNmb3Jt
KDEsMCwwLDEsMCwwKTsgZy5jbGVhclJlY3QoMCwwLGMud2lkdGgsYy5oZWlnaHQpOwogIGcuc2V0
VHJhbnNmb3JtKGQqRy5zLDAsMCxkKkcucyxkKkcueCxkKkcueSk7CiAgZy5kcmF3SW1hZ2Uoc2F5
ZmEsMCwwKTsgZy5kcmF3SW1hZ2UoaW5rLDAsMCk7Cn0KY29uc3Qgbm9rdGE9ZT0+WyhlLmNsaWVu
dFgtRy54KS9HLnMsKGUuY2xpZW50WS1HLnkpL0cuc107CmZ1bmN0aW9uIGJ1eXV0KGssY3gsY3kp
ewogIGNvbnN0IHM9TWF0aC5taW4oMTIsTWF0aC5tYXgoLjEsRy5zKmspKTsgaz1zL0cuczsKICBH
PXtzLHg6Y3gtKGN4LUcueCkqayx5OmN5LShjeS1HLnkpKmt9Owp9CmMub25wb2ludGVyZG93bj1l
PT57CiAgYy5zZXRQb2ludGVyQ2FwdHVyZShlLnBvaW50ZXJJZCk7IHBhcm1hay5zZXQoZS5wb2lu
dGVySWQsW2UuY2xpZW50WCxlLmNsaWVudFldKTsKICBpZihwYXJtYWsuc2l6ZT4xKXsgaWYoc2lt
ZGlraSl7c2ltZGlraT1udWxsO2NpemdpbGVyLnBvcCgpO2dlY21pcy5wb3AoKTttdXJla2tlcCgp
O30gcmV0dXJuOyB9CiAgaWYoYXJhYz09PSdlbCcpcmV0dXJuOwogIGdlY21pcy5wdXNoKGNpemdp
bGVyLnNsaWNlKCkpOwogIG1lbnUobnVsbCk7CiAgY29uc3QgYWQ9YXJhYz09PSdrYWxlbSc/dWM6
YXJhYywgbz1hZD09PSdzZWtpbCc/QS5rYWxlbTpBW2FkXTsKICBzaW1kaWtpPXt0OmFkLGs6c2Vr
aWwscjpvLnJ8fCcjMDAwJyxhY2k6by5hY2ksdzpvLmIvRy5zLHA6W25va3RhKGUpLG5va3RhKGUp
XX07CiAgY2l6Z2lsZXIucHVzaChzaW1kaWtpKTsgY2l6KHNpbWRpa2kpOyBnb3N0ZXIoKTsKfTsK
Yy5vbnBvaW50ZXJtb3ZlPWU9PnsKICBjb25zdCBlc2tpPXBhcm1hay5nZXQoZS5wb2ludGVySWQp
OyBpZighZXNraSlyZXR1cm47CiAgaWYocGFybWFrLnNpemU9PT0yKXsKICAgIGNvbnN0IG9ydGE9
KCk9Pntjb25zdCBbYSxiXT1bLi4ucGFybWFrLnZhbHVlcygpXTtyZXR1cm4gWyhhWzBdK2JbMF0p
LzIsKGFbMV0rYlsxXSkvMixNYXRoLmh5cG90KGFbMF0tYlswXSxhWzFdLWJbMV0pXX07CiAgICBj
b25zdCBvPW9ydGEoKTsgcGFybWFrLnNldChlLnBvaW50ZXJJZCxbZS5jbGllbnRYLGUuY2xpZW50
WV0pOyBjb25zdCB5PW9ydGEoKTsKICAgIGJ1eXV0KHlbMl0vKG9bMl18fDEpLG9bMF0sb1sxXSk7
IEcueCs9eVswXS1vWzBdOyBHLnkrPXlbMV0tb1sxXTsgZ29zdGVyKCk7IHJldHVybjsKICB9CiAg
cGFybWFrLnNldChlLnBvaW50ZXJJZCxbZS5jbGllbnRYLGUuY2xpZW50WV0pOwogIGlmKHNpbWRp
a2kpeyBzaW1kaWtpLnAucHVzaChub2t0YShlKSk7IGlmKHNpbWRpa2kudD09PSdzZWtpbCd8fHNp
bWRpa2kudD09PSdmb3Nmb3InKW11cmVra2VwKCk7IGVsc2V7Y2l6KHsuLi5zaW1kaWtpLHA6c2lt
ZGlraS5wLnNsaWNlKC0yKX0pO2dvc3RlcigpO30gfQogIGVsc2UgaWYoYXJhYz09PSdlbCcpeyBH
LngrPWUuY2xpZW50WC1lc2tpWzBdOyBHLnkrPWUuY2xpZW50WS1lc2tpWzFdOyBnb3N0ZXIoKTsg
fQp9OwpjLm9ucG9pbnRlcnVwPWMub25wb2ludGVyY2FuY2VsPWU9PntwYXJtYWsuZGVsZXRlKGUu
cG9pbnRlcklkKTtzaW1kaWtpPW51bGw7fTsKYy5vbndoZWVsPWU9PntlLnByZXZlbnREZWZhdWx0
KCk7YnV5dXQoZS5kZWx0YVk8MD8xLjE1Oi44NyxlLmNsaWVudFgsZS5jbGllbnRZKTtnb3N0ZXIo
KTt9OwoKZnVuY3Rpb24gc2VjKHQpe2FyYWM9dDtkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCdb
ZGF0YS10XScpLmZvckVhY2goYj0+Yi5jbGFzc0xpc3QudG9nZ2xlKCdvbicsYi5kYXRhc2V0LnQ9
PT10KSk7fQpkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCdbZGF0YS10XScpLmZvckVhY2goYj0+
Yi5vbmNsaWNrPSgpPT57CiAgY29uc3QgdD1iLmRhdGFzZXQudCwga2FwYXQ9YXJhYz09PXQmJmFj
aWs9PT10OyBzZWModCk7IG1lbnUodD09PSdlbCd8fGthcGF0P251bGw6dCk7Cn0pOwokKCdtaW5p
Jykub25jbGljaz0oKT0+ewogIGNvbnN0IGt1Y3VrPSQoJ2FyYWMnKS5jbGFzc0xpc3QudG9nZ2xl
KCdtaW5pJyk7CiAgJCgnbWluaScpLnRleHRDb250ZW50PWt1Y3VrPyfinI/vuI8nOid6ZWtpIEth
bGVtIOKWtCc7IG1lbnUobnVsbCk7Cn07CiQoJ3VzdCcpLm9uY2xpY2s9KCk9PnttZW51KG51bGwp
OyBpZih3aW5kb3cuX3EpX3EucHVzaChbJ3VzdCddKTt9OwokKCdheWFyJykub25jbGljaz0oKT0+
bWVudShhY2lrPT09J2F5YXInP251bGw6J2F5YXInKTsKJCgnZ2VyaScpLm9uY2xpY2s9KCk9Pntp
ZihnZWNtaXMubGVuZ3RoKXtjaXpnaWxlcj1nZWNtaXMucG9wKCk7bXVyZWtrZXAoKTt9fTsKJCgn
c2lsJykub25jbGljaz0oKT0+e2lmKGNpemdpbGVyLmxlbmd0aCl7Z2VjbWlzLnB1c2goY2l6Z2ls
ZXIpO2NpemdpbGVyPVtdO211cmVra2VwKCk7fX07CiQoJ2NpaycpLm9uY2xpY2s9KCk9PnsKICBp
ZighY29uZmlybSgnw4fEsWvEsWxzxLFuIG3EsT8gS2F5ZGVkaWxtZW1pxZ8geWF6xLFsYXIgc2ls
aW5pci4nKSlyZXR1cm47CiAgaWYod2luZG93LkFuZHJvaWQpQW5kcm9pZC5jaWtpcygpOyBlbHNl
eyB3aW5kb3cuY2xvc2UoKTsgJCgnYmlsZ2knKS50ZXh0Q29udGVudD0nVGFyYXnEsWPEsWRhIHNl
a21leWkga2FwYXRhcmFrIMOnxLFrxLFuLic7IH0KfTsKJCgnYWMnKS5vbmNsaWNrPSgpPT4kKCdk
b3N5YScpLmNsaWNrKCk7CiQoJ2theWRldCcpLm9uY2xpY2s9KCk9PnsKICBjb25zdCBrPWRvY3Vt
ZW50LmNyZWF0ZUVsZW1lbnQoJ2NhbnZhcycpOyBrLndpZHRoPWluay53aWR0aDsgay5oZWlnaHQ9
aW5rLmhlaWdodDsKICBjb25zdCB4PWsuZ2V0Q29udGV4dCgnMmQnKTsgeC5kcmF3SW1hZ2Uoc2F5
ZmEsMCwwKTsgeC5kcmF3SW1hZ2UoaW5rLDAsMCk7CiAgaWYod2luZG93LkFuZHJvaWQpe0FuZHJv
aWQua2F5ZGV0KGsudG9EYXRhVVJMKCdpbWFnZS9wbmcnKSwnemVraWthbGVtXycrRGF0ZS5ub3co
KSsnLnBuZycpO3JldHVybjt9CiAgay50b0Jsb2IoYj0+e2NvbnN0IGE9ZG9jdW1lbnQuY3JlYXRl
RWxlbWVudCgnYScpO2EuaHJlZj1VUkwuY3JlYXRlT2JqZWN0VVJMKGIpO2EuZG93bmxvYWQ9J3pl
a2lrYWxlbV8nK0RhdGUubm93KCkrJy5wbmcnO2EuY2xpY2soKTt9KTsKfTsKYXN5bmMgZnVuY3Rp
b24gcGRmU2F5ZmEoeWVuaSl7CiAgY29uc3Qgcz1hd2FpdCBwZGYuZ2V0UGFnZSh5ZW5pKSwgdjA9
cy5nZXRWaWV3cG9ydCh7c2NhbGU6MX0pOwogIGNvbnN0IHY9cy5nZXRWaWV3cG9ydCh7c2NhbGU6
MTgwMC9NYXRoLm1heCh2MC53aWR0aCx2MC5oZWlnaHQpfSk7CiAgY29uc3Qgaz1kb2N1bWVudC5j
cmVhdGVFbGVtZW50KCdjYW52YXMnKTsgay53aWR0aD12LndpZHRoOyBrLmhlaWdodD12LmhlaWdo
dDsKICBhd2FpdCBzLnJlbmRlcih7Y2FudmFzQ29udGV4dDprLmdldENvbnRleHQoJzJkJyksdmll
d3BvcnQ6dn0pLnByb21pc2U7CiAgc2F5ZmFsYXJbbl09e2NpemdpbGVyLGdlY21pc307CiAgbj15
ZW5pOyAoe2NpemdpbGVyLGdlY21pc309c2F5ZmFsYXJbbl18fHtjaXpnaWxlcjpbXSxnZWNtaXM6
W119KTsKICAkKCdubycpLnRleHRDb250ZW50PW4rJyAvICcrcGRmLm51bVBhZ2VzOyB5ZW5pU2F5
ZmEoayxrLndpZHRoLGsuaGVpZ2h0KTsKfQokKCdvbmNlJykub25jbGljaz0oKT0+e2lmKG4+MSlw
ZGZTYXlmYShuLTEpO307CiQoJ3NvbnJhJykub25jbGljaz0oKT0+e2lmKG48cGRmLm51bVBhZ2Vz
KXBkZlNheWZhKG4rMSk7fTsKJCgnZG9zeWEnKS5vbmNoYW5nZT1hc3luYyBlPT57CiAgY29uc3Qg
Zj1lLnRhcmdldC5maWxlc1swXTsgZS50YXJnZXQudmFsdWU9Jyc7IGlmKCFmKXJldHVybjsKICB0
cnl7CiAgICBpZihmLnR5cGU9PT0nYXBwbGljYXRpb24vcGRmJ3x8L1wucGRmJC9pLnRlc3QoZi5u
YW1lKSl7CiAgICAgIHBkZmpzTGliLkdsb2JhbFdvcmtlck9wdGlvbnMud29ya2VyU3JjPSdodHRw
czovL2NkbmpzLmNsb3VkZmxhcmUuY29tL2FqYXgvbGlicy9wZGYuanMvMy4xMS4xNzQvcGRmLndv
cmtlci5taW4uanMnOwogICAgICBjb25zdCB5ZW5pPWF3YWl0IHBkZmpzTGliLmdldERvY3VtZW50
KHtkYXRhOmF3YWl0IGYuYXJyYXlCdWZmZXIoKSxpc0V2YWxTdXBwb3J0ZWQ6ZmFsc2V9KS5wcm9t
aXNlOwogICAgICBwZGY9eWVuaTsgc2F5ZmFsYXI9e307IGNpemdpbGVyPVtdOyBnZWNtaXM9W107
IG49MTsKICAgICAgYXdhaXQgcGRmU2F5ZmEoMSk7IHNheWZhbGFyPXt9OyBjaXpnaWxlcj1bXTsg
Z2VjbWlzPVtdOyBtdXJla2tlcCgpOyAkKCdzYXlmYScpLmhpZGRlbj1mYWxzZTsKICAgIH1lbHNl
ewogICAgICBjb25zdCBpPW5ldyBJbWFnZSgpOyBpLnNyYz1VUkwuY3JlYXRlT2JqZWN0VVJMKGYp
OyBhd2FpdCBpLmRlY29kZSgpOwogICAgICBwZGY9bnVsbDsgY2l6Z2lsZXI9W107IGdlY21pcz1b
XTsgJCgnc2F5ZmEnKS5oaWRkZW49dHJ1ZTsgeWVuaVNheWZhKGksaS5uYXR1cmFsV2lkdGgsaS5u
YXR1cmFsSGVpZ2h0KTsKICAgIH0KICAgICQoJ2JpbGdpJykudGV4dENvbnRlbnQ9Jyc7IGJvc1Nh
eWZhPWZhbHNlOyBzZWMoJ2VsJyk7IG1lbnUobnVsbCk7CiAgfWNhdGNoKGVycil7JCgnYmlsZ2kn
KS50ZXh0Q29udGVudD0nRG9zeWEgYcOnxLFsYW1hZMSxLiBQREYgacOnaW4gaW50ZXJuZXQgZ2Vy
ZWtpcjsgcmVzaW0geWEgZGEgUERGIHNlw6dpbi4nO30KfTsKb25yZXNpemU9Z29zdGVyOyBjLnN0
eWxlLmJhY2tncm91bmQ9dGFodGE7IHNlYygna2FsZW0nKTsgYm9zKCk7Cjwvc2NyaXB0Pgo8c2Ny
aXB0Pgp3aW5kb3cuX3E9W107CndpbmRvdy5BbmRyb2lkPXtjaWtpcygpe19xLnB1c2goWydjaWsn
XSl9LGtheWRldChkLG4pe19xLnB1c2goWydrYXlkZXQnLGQsbl0pfX07CmZ1bmN0aW9uIGJpbGRp
cihtKXtsZXQgZD1kb2N1bWVudC5nZXRFbGVtZW50QnlJZCgnYmlsZGlyJyk7aWYoIWQpe2Q9ZG9j
dW1lbnQuY3JlYXRlRWxlbWVudCgnZGl2Jyk7ZC5pZD0nYmlsZGlyJzsKZC5zdHlsZS5jc3NUZXh0
PSdwb3NpdGlvbjpmaXhlZDtsZWZ0OjEwJTtyaWdodDoxMCU7dG9wOjQwJTtwYWRkaW5nOjE0cHg7
YmFja2dyb3VuZDojMjIyO2NvbG9yOiNmZmY7Ym9yZGVyLXJhZGl1czoxMHB4O3RleHQtYWxpZ246
Y2VudGVyO3otaW5kZXg6OTk5OTtwb2ludGVyLWV2ZW50czpub25lJztkb2N1bWVudC5ib2R5LmFw
cGVuZENoaWxkKGQpO30KZC50ZXh0Q29udGVudD1tO2QuaGlkZGVuPWZhbHNlO2NsZWFyVGltZW91
dChkLnQpO2QudD1zZXRUaW1lb3V0KCgpPT5kLmhpZGRlbj10cnVlLDMwMDApO30KbGV0IF9zbT0n
Jyxfc3Q9MDsKd2luZG93LmNvbmZpcm09bT0+e2lmKG09PT1fc20mJkRhdGUubm93KCktX3N0PDMw
MDApe19zbT0nJztyZXR1cm4gdHJ1ZTt9X3NtPW07X3N0PURhdGUubm93KCk7YmlsZGlyKG0rJyBP
bmF5IGnDp2luIHRla3JhciBkb2t1bnVuLicpO3JldHVybiBmYWxzZTt9Owpkb2N1bWVudC5nZXRF
bGVtZW50QnlJZCgnYWMnKS5vbmNsaWNrPSgpPT5fcS5wdXNoKFsnYWMnXSk7Cjwvc2NyaXB0Pgo8
L2JvZHk+CjwvaHRtbD4K
"""

ANDROID = platform == "android"
if ANDROID:
    from jnius import autoclass, cast, PythonJavaClass, java_method
    from android.runnable import run_on_ui_thread

    class Cevap(PythonJavaClass):
        __javainterfaces__ = ["android/webkit/ValueCallback"]
        __javacontext__ = "app"

        def __init__(self, islev):
            super().__init__()
            self.islev = islev

        @java_method("(Ljava/lang/Object;)V")
        def onReceiveValue(self, deger):
            metin = str(deger)
            Clock.schedule_once(lambda dt: self.islev(metin), 0)
else:
    def run_on_ui_thread(f):
        return f


def zd_ust():
    """Diğer programların üzerinde yazan kalem (zekiust.py)."""
    import zekiust
    return vars(zekiust)


def depolama_izni():
    """Resim/PDF açmak ve kaydetmek için dosya izni ister."""
    try:
        act = autoclass("org.kivy.android.PythonActivity").mActivity
        if autoclass("android.os.Build$VERSION").SDK_INT >= 30:
            if not autoclass("android.os.Environment").isExternalStorageManager():
                Settings = autoclass("android.provider.Settings")
                uri = autoclass("android.net.Uri").parse("package:" + act.getPackageName())
                act.startActivity(autoclass("android.content.Intent")(
                    Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, uri))
        else:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.READ_EXTERNAL_STORAGE,
                                 Permission.WRITE_EXTERNAL_STORAGE])
    except Exception as e:
        print("izin:", e)


class ZekiKalemApp(App):
    title = "Zeki Kalem"
    web = None
    saat = None
    ust = None   # "Her yerde" (diğer programların üzerinde) kalemi

    def build(self):
        metin = "" if ANDROID else "Zeki Kalem yalnızca Android'de çalışır."
        return Label(text=metin, color=(0, 0, 0, 1))

    def on_start(self):
        if ANDROID:
            self.cevap = Cevap(self.gelen)
            self.web_ac()
            depolama_izni()
            self.saat = Clock.schedule_interval(lambda dt: self.sor(), 0.25)

    def on_pause(self):
        return True

    def on_stop(self):
        if self.saat:
            self.saat.cancel()
        if self.ust is not None:
            self.ust.on_stop()
            self.ust.on_resume()
        if ANDROID:
            self.web_kapat()

    @run_on_ui_thread
    def web_ac(self):
        act = autoclass("org.kivy.android.PythonActivity").mActivity
        web = autoclass("android.webkit.WebView")(act)
        ayar = web.getSettings()
        ayar.setJavaScriptEnabled(True)
        ayar.setDomStorageEnabled(True)
        web.setFocusable(False)  # geri tuşu menüye kalsın
        web.setBackgroundColor(-1)
        html = base64.b64decode(HTML_B64).decode("utf-8")
        web.loadDataWithBaseURL("https://zekikalem.local/", html,
                                "text/html", "utf-8", None)
        boyut = autoclass("android.view.ViewGroup$LayoutParams")(-1, -1)
        act.addContentView(web, boyut)
        self.web = web

    @run_on_ui_thread
    def web_kapat(self):
        web, self.web = self.web, None
        if web is not None:
            web.setVisibility(8)  # önce hemen gizle
            # getParent() ViewParent döndürür; removeView ViewGroup'tadır
            cast("android.view.ViewGroup", web.getParent()).removeView(web)
            web.destroy()

    @run_on_ui_thread
    def gorunur(self, evet):
        if self.web is not None:
            self.web.setVisibility(0 if evet else 8)

    @run_on_ui_thread
    def js(self, kod, cevap=None):
        if self.web is not None:
            self.web.evaluateJavascript(kod, cevap)

    def sor(self):
        self.js("JSON.stringify(window._q ? _q.splice(0) : [])", self.cevap)

    def bildir(self, metin):
        self.js("bildir(%s)" % json.dumps(metin))

    def gelen(self, ham):
        try:
            for is_ in json.loads(json.loads(ham) or "[]"):
                if is_[0] == "cik":
                    self.stop()
                elif is_[0] == "ust":
                    self.ustte_ac()
                elif is_[0] == "ac":
                    self.dosya_sec()
                elif is_[0] == "kaydet":
                    self.kaydet(is_[1], is_[2])
        except Exception as e:
            self.bildir("Hata: %s" % e)

    def ustte_ac(self):
        if self.ust is None:
            kod = zd_ust()
            kod["flash"] = lambda root, metin, secs=3.0: self.bildir(metin)
            ust = kod["ZekiKalemApp"]()
            ust.path = os.path.join(ust.user_data_dir, "zeki_kalem_ayar.json")
            ust.settings = ust.load_settings()
            ust.overlay = None
            self.ust = ust
        self.ust.start_overlay()

    def on_resume(self):
        if self.ust is not None:
            self.ust.on_resume()

    def kaydet(self, veri, ad):
        os.makedirs(KAYIT_KLASORU, exist_ok=True)
        with open(os.path.join(KAYIT_KLASORU, ad), "wb") as f:
            f.write(base64.b64decode(veri.split(",", 1)[1]))
        self.bildir("Kaydedildi: Pictures/ZekiKalem/" + ad)

    def dosya_sec(self):
        self.gorunur(False)  # Kivy penceresi görünsün
        kutu = BoxLayout(orientation="vertical")
        liste = FileChooserListView(
            path="/storage/emulated/0",
            filters=["*.[pP][nN][gG]", "*.[jJ][pP][gG]",
                     "*.[jJ][pP][eE][gG]", "*.[pP][dD][fF]"])
        alt = BoxLayout(size_hint_y=0.12)
        iptal = Button(text="İptal")
        tamam = Button(text="Aç")
        alt.add_widget(iptal)
        alt.add_widget(tamam)
        kutu.add_widget(liste)
        kutu.add_widget(alt)
        pencere = Popup(title="Resim veya PDF seç", content=kutu)

        def ac(*a):
            if not liste.selection:
                return
            yol = liste.selection[0]
            pencere.dismiss()
            self.yukle(yol)

        iptal.bind(on_release=pencere.dismiss)
        tamam.bind(on_release=ac)
        pencere.bind(on_dismiss=lambda *a: self.gorunur(True))
        pencere.open()

    def yukle(self, yol):
        try:
            with open(yol, "rb") as f:
                veri = base64.b64encode(f.read()).decode("ascii")
            uz = os.path.splitext(yol)[1].lower()
            tur = "application/pdf" if uz == ".pdf" else (
                "image/png" if uz == ".png" else "image/jpeg")
            self.js(
                "(()=>{const u=Uint8Array.from(atob('%s'),c=>c.charCodeAt(0));"
                "const f=new File([u],%s,{type:'%s'});"
                "document.getElementById('dosya').onchange("
                "{target:{files:[f],value:''}});})()"
                % (veri, json.dumps(os.path.basename(yol)), tur))
        except Exception as e:
            self.bildir("Dosya açılamadı: %s" % e)


if __name__ == "__main__":
    ZekiKalemApp().run()
