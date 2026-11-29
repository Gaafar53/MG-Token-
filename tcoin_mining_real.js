const crypto = require('crypto');
const fs = require('fs');
const { ethers } = require('ethers');
const readline = require('readline');
const rl = readline.createInterface({input: process.stdin, output: process.stdout});
const ask = q => new Promise(r=>rl.question(q,a=>r(a)));

// ===== الإعدادات النهائية =====
const CONTRACT = "0x148f95e0364b1d290676f791e7c9500cb839eeaa"; // عقد T-COIN
const WITHDRAW_TO = "0x148f95e0364b1d290676f791e7c9500cb839eeaa"; // السحب للعقد نفسه
const MINER_WALLET = "0x7564ac8dc5dcfa570a11dd3b21f579aee8e41982"; // محفظة 【entity-OKX¦canonical_name=OKX】 بتاعتك
const RPC = "https://rpc.xlayer.tech"; // X Layer - غاز OKB
const REWARD = "1000";
const TARGET = "0000ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
let prevHash = "895c3d8c10832b47424690f3db6b0dfef4dd0fd2fa4f0d81ac7e8c0e5b5b5b";
let nonce = 0; let blockNum = 7737009; let totalMined = 0; let totalHashes = 0; let startTime = Date.now();

async function main(){
  let key = (await ask("Private Key محفظة OKX 0x7564...: ")).trim().replace(/\s/g,"");
  if(!key.startsWith("0x")) key = "0x"+key;
  rl.close();
  if(key.length !== 66){ console.log("❌ المفتاح لازم 66 حرف"); return; }
  const provider = new ethers.providers.JsonRpcProvider(RPC);
  const wallet = new ethers.Wallet(key, provider);
  console.log(`المحفظة: ${wallet.address}`);
  if(wallet.address.toLowerCase() !== MINER_WALLET.toLowerCase()){ console.log("⚠️ دي مش محفظة 0x7564... - اتأكد انك دخلت مفتاح OKX الصح"); }
  const c = new ethers.Contract(CONTRACT, ["function mint(address to,uint256 amount)","function transfer(address to,uint256 amount) returns (bool)","function balanceOf(address) view returns (uint256)","function owner() view returns (address)"], wallet);
  const okb = await provider.getBalance(wallet.address);
  console.log("⛏️ تعدين حقيقي - T-COIN على X Layer");
  console.log(`Genesis: 6cb2386d58e2de1e2ac773ff31953505f06db64bec566beb5592016eb3b400ef`);
  console.log(`Prev: ${prevHash}`);
  console.log(`التعدين من: ${MINER_WALLET}`);
  console.log(`السحب إلى: ${WITHDRAW_TO}`);
  console.log(`OKB: ${ethers.utils.formatEther(okb)} OKB`);
  if(okb.eq(0)){ console.log("❌ مفيش OKB - اشحن OKB على X Layer"); return; }
  try{ console.log(`رصيد السحب 0x148f... قبل: ${ethers.utils.formatUnits(await c.balanceOf(WITHDRAW_TO),18)} T-COIN`); }catch(e){ console.log("قراءة الرصيد:", e.message); }
  console.log("يبدأ التعدين الحقيقي...\n");
  setInterval(async () => {
    for(let i=0; i<5000; i++){
      nonce++; totalHashes++;
      const data = `${nonce}${prevHash}${wallet.address}${CONTRACT}${blockNum}`;
      const hash = crypto.createHash('sha256').update(data).digest('hex');
      if(hash < TARGET){
        console.log(`\n✅ بلوك حقيقي #${blockNum} Hash: ${hash} Nonce: ${nonce}`);
        const block = { index: blockNum, hash, prev: prevHash, nonce, reward: REWARD+" T-COIN", from: MINER_WALLET, to: WITHDRAW_TO, chain: "X Layer 196", time: new Date().toISOString() };
        fs.appendFileSync('chain_7737003.json', JSON.stringify(block)+"\n");
        console.log(`   💸 سحب تلقائي ${REWARD} T-COIN -> 0x148f...`);
        try{
          const amount = ethers.utils.parseUnits(REWARD, 18);
          let tx;
          try{ tx = await c.mint(WITHDRAW_TO, amount, {gasLimit:200000}); console.log("   🔨 mint"); }
          catch(e){ tx = await c.transfer(WITHDRAW_TO, amount, {gasLimit:200000}); console.log("   🔁 transfer"); }
          console.log(`   🚀 Tx: ${tx.hash}`);
          console.log(`   🔗 https://www.oklink.com/xlayer/tx/${tx.hash}`);
          const receipt = await tx.wait();
          console.log(`   ✅ تم السحب! Status: ${receipt.status}`);
          fs.appendFileSync('withdrawals.json', JSON.stringify({ block: blockNum, hash, tx: tx.hash, to: WITHDRAW_TO, reward: REWARD })+"\n");
          console.log(`   💰 رصيد 0x148f... بعد: ${ethers.utils.formatUnits(await c.balanceOf(WITHDRAW_TO),18)} T-COIN`);
        }catch(err){ console.log(`   ❌ فشل السحب: ${err.message}`); fs.appendFileSync('pending_withdraw.json', JSON.stringify({ block: blockNum, hash, nonce, error: err.message })+"\n"); }
        totalMined += 1000;
        console.log(`   📊 إجمالي اتعدن: ${totalMined} T-COIN`);
        prevHash = hash; blockNum++; break;
      }
    }
    if(nonce % 50000 === 0) console.log(`⛏️ ${totalHashes} هاش - اتعدن: ${totalMined} - غاز OKB`);
  }, 10);
}
main().catch(e=>console.error("❌", e.message));
