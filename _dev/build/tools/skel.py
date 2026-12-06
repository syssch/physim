import re,sys
s=open(sys.argv[1]).read()
def rep(m):
    body=m.group(2)
    if 'importmap' in m.group(1) or len(body)<300: return m.group(0)
    return m.group(1)+f'/* {len(body)} chars of JS */</script>'
s=re.sub(r'(<script[^>]*>)([\s\S]*?)</script>',rep,s)
s=re.sub(r'\n\s*\n','\n',s)
print(s)
