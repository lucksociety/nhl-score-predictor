import assert from 'node:assert/strict';
import M from '../js/model.js';
import {gameEmbed} from '../js/discord_embeds.mjs';
const pairs = [[1,2],[1,2],[1,2],[1,2],[3,4],[3,4],[3,4],[0,1],[0,1],[4,1]];
const r={a:pairs.map(x=>x[0]),h:pairs.map(x=>x[1]),tie:new Uint8Array(10),og:new Uint8Array(10),en:new Uint8Array(10),n:10};
let out=M.analyze(r);
assert.equal(out.exactScore.x,1);assert.equal(out.exactScore.y,2);
assert.equal(out.exactScore.p,.4);
assert(Math.abs(out.scoreConcentration.top3-.9)<1e-12);
assert(Math.abs(out.scoreConcentration.top5-1)<1e-12);
// Global mode can belong to the less likely winner: constrain the exact pick.
r.a=[4,4,4,4,0,0,1,1,2,2];r.h=[1,1,1,1,1,1,2,2,3,3];
out=M.analyze(r);assert(out.pHome>.5);assert(out.exactScore.y>out.exactScore.x);
// The existing primary point prediction remains a distinct minimum-error objective.
const g={away:'AAA',home:'BBB',time:'7 PM',pick:{away:3,home:2},exactScore:{away:1,home:2,pScore:.12},
 pAway:.4,pHome:.6,pOT:.2,xg:[2.7,3],leans:{o55:.5,o65:.4,homeM15:.3,awayM15:.2}};
const card=gameEmbed(g).description;
assert(card.includes('AAA 3 – 2 BBB'));assert(card.includes('AAA 1–2 BBB · 12.0%'));
assert(card.includes('exact scores are uncertain'));
console.log('Winner-consistent exact score, mass and primary-score separation passed');
