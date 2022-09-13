import subprocess


r = subprocess.run(["netsh", "wlan", "show", "network"], capture_output=True, text=True).stdout
print('#' * 59)
print(r)
print('#'*27 +' FIM '+ '#'*27)

ls = r.split('\n')
print('\n' + '#' * 59)
print(ls)
print('#'*27 +' FIM '+ '#'*27)

ssid = [k for k in ls if 'SSID' in k]
print('\n' + '#' * 59)
print(ssid)
print('#'*27 +' FIM '+ '#'*27)

ssid = [v.strip() for k,v in (p.split(':') for p in ls if 'SSID' in p)]
print('\n' + '#' * 59)
print(ssid)
print('#'*27 +' FIM '+ '#'*27)