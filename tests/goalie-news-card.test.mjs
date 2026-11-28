import assert from 'node:assert/strict';
import {gameEmbed} from '../js/discord_embeds.mjs';
const g={away:'AAA',home:'BBB',time:'7 PM',start:'2099-11-28T00:00:00Z',state:'FUT',pick:{away:3,home:2},pAway:.6,pHome:.4,pOT:.2,xg:[3,2],
 goalies:{away:{name:'First Goalie'},home:{name:'Second Goalie',status:'Confirmed'}},leans:{o55:.5,o65:.4,homeM15:.2,awayM15:.3},
 availability:{checkedAt:'now',goalieNews:{status:'available',checkedAt:'now',sides:{home:{name:'Second Goalie',previousName:'Old Starter'}}}}};
let description=gameEmbed(g).description;
assert(description.includes('Goalie (prob.) vs Goalie (confirmed)'));
assert(description.includes('confirmed change Starter → Goalie'));
g.availability.goalieNews.status='unavailable';description=gameEmbed(g).description;
assert(description.includes('ESPN starter status retained'));
console.log('NHL explicit starter confirmations, changes and news outage disclosure passed');
