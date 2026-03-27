import json, os, subprocess

# 1. Ensure server ID exists
if not os.path.exists('../ids/id-server.json'):
    subprocess.run(['node', '/Troupe/rt/built/p2p/mkid.js', '--outfile=../ids/id-server.json'])
    
with open('../ids/id-server.json') as f:
    sid = json.load(f)['id']

# 2. Ensure client ID exists
if not os.path.exists('../ids/id-client.json'):
    subprocess.run(['node', '/Troupe/rt/built/p2p/mkid.js', '--outfile=../ids/id-client.json'])
    
with open('../ids/id-client.json') as f:
    cid = json.load(f)['id']

# 3. Update Server's trustmap (GoT.json) so Server trusts our Client node
with open('../trustmaps/GoT.json', 'r') as f:
    got_map = json.load(f)

# Remove any old auto-injected client entries
got_map = [entry for entry in got_map if entry.get('_auto') != True]
got_map.append({"id": cid, "level": "alice,bob", "_auto": True})

with open('../trustmaps/GoT.json', 'w') as f:
    json.dump(got_map, f, indent=2)

# 4. Update Client's trustmap (client.json) so Client trusts our Server node
with open('../trustmaps/client.json', 'w') as f:
    json.dump([{"id": sid, "level": "alice,bob"}], f, indent=2)

# 5. Update Makefile to start client with its ID
with open('Makefile', 'r') as f:
    makefile = f.read()
if '--id=../ids/id-client.json' not in makefile:
    makefile = makefile.replace(
        'node $(TROUPE)/rt/built/troupe.js -f=./out/dating-client.js --trustmap=../trustmaps/client.json',
        'node $(TROUPE)/rt/built/troupe.js -f=./out/dating-client.js --trustmap=../trustmaps/client.json --id=../ids/id-client.json'
    )
    with open('Makefile', 'w') as f:
        f.write(makefile)

# 6. Update dating-client.trp with Server ID
import re
with open('dating-client.trp', 'r') as f:
    code = f.read()
code = re.sub(r'let val serverNode = ".*?"', f'let val serverNode = "{sid}"', code)
with open('dating-client.trp', 'w') as f:
    f.write(code)

print("Setup completed! Client ID generated and Server trustmap updated.")
