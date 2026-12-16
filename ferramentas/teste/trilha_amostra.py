"""Grava amostras da trilha de orquestra sem tocar (OfflineAudioContext) e mede o volume.
Uso: python3 ferramentas/teste/trilha_amostra.py PASTA [segundos] [musica[:trecho_inicial] ...]
Junta os trechos gravados exatamente como tocam no jogo (modo gravado)."""
import asyncio,sys,base64,os,subprocess,json
from playwright.async_api import async_playwright
OUT=sys.argv[1];SEG=float(sys.argv[2]) if len(sys.argv)>2 else 40
JS=open(os.path.join(os.path.dirname(__file__),'..','..','fonte','comum','trilha.js')).read()
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch();pg=await br.new_page();erros=[];pg.on('pageerror',lambda e:erros.append(str(e)))
        await pg.set_content('<html><body><script>'+JS+'</script></body></html>')
        nomes=sys.argv[3:] or await pg.evaluate('Object.keys(TRILHA.S)')
        for n in nomes:
            n,ini=(n.split(':')+['0'])[:2]
            r=await pg.evaluate('''async([n,seg,ini])=>{const b=await TRILHA.amostraGravada(n,seg,ini);const L=b.getChannelData(0),R=b.getChannelData(1),N=L.length;
              let pk=0,s2=0;const buf=new DataView(new ArrayBuffer(44+N*4));const w=(o,str)=>{for(let i=0;i<str.length;i++)buf.setUint8(o+i,str.charCodeAt(i))};
              w(0,'RIFF');buf.setUint32(4,36+N*4,true);w(8,'WAVE');w(12,'fmt ');buf.setUint32(16,16,true);buf.setUint16(20,1,true);buf.setUint16(22,2,true);buf.setUint32(24,44100,true);buf.setUint32(28,44100*4,true);buf.setUint16(32,4,true);buf.setUint16(34,16,true);w(36,'data');buf.setUint32(40,N*4,true);
              for(let i=0;i<N;i++){const a=L[i],c=R[i];pk=Math.max(pk,Math.abs(a),Math.abs(c));s2+=a*a;buf.setInt16(44+i*4,Math.max(-1,Math.min(1,a))*32767,true);buf.setInt16(46+i*4,Math.max(-1,Math.min(1,c))*32767,true)}
              let bin='';const u=new Uint8Array(buf.buffer);for(let i=0;i<u.length;i+=32768)bin+=String.fromCharCode.apply(null,u.subarray(i,i+32768));
              return {pk,rms:Math.sqrt(s2/N),b64:btoa(bin)}}''',[n,SEG,int(ini)])
            wav=os.path.join(OUT,n+'.wav');open(wav,'wb').write(base64.b64decode(r['b64']))
            import math;print(f"{n:12s} pico {r['pk']:.2f}  rms {20*math.log10(max(r['rms'],1e-9)):.1f} dBFS")
        print('erros:',erros[:3]);await br.close()
asyncio.run(main())
