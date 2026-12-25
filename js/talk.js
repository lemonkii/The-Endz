// Press F near someone and they stop, turn to you and say something. What they say depends on who they are, where they are and the weather.
import * as THREE from 'three';

const TAU = Math.PI * 2, wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, REACH = 2.3, COUNTER = 3.1;
const SAY = {
  grocer: ['Veg is fresh. Well, it was fresh this morning.', 'Bags are 10p. I don\'t make the rules, I just enforce them.', 'If you\'re after coriander, that\'s the last of it.', 'We shut at eleven. Or when I\'ve had enough.'],
  offy: ['Fridge on the left is cold. Fridge on the right is trying its best.', 'No, I can\'t break a fifty.', 'You want a bag for that? Think carefully.', 'Crisps are three for two. Not those ones.'],
  pound: ['Everything\'s a pound. Except the things that aren\'t.', 'Batteries by the till, umbrellas by the door.', 'We had fairy lights. They went in August.', 'Nobody ever comes in for just one thing.'],
  dots: ['Tea\'s in the pot. Been in there a while, mind.', 'Full breakfast all day. That\'s a promise and a warning.', 'Sit anywhere, love. Not there, that\'s Ken\'s.', 'You look like you need a bacon roll.'],
  maureen: ['Tea? You look like you\'ve walked miles.', 'The scones are from today. The jam I can\'t speak for.', 'Mind the wobbly table.', 'We don\'t do oat milk. We do milk.'],
  chips: ['Salt and vinegar?', 'Five minutes on the cod. It\'s always five minutes.', 'Open or wrapped?', 'Scraps are free if you ask nicely.'],
  kebab: ['Chilli sauce? How brave are you feeling?', 'Best kebab on this road. Only kebab on this road.', 'Salad on that? Go on, for balance.', 'Come back after midnight, that\'s when it gets lively.'],
  barber: ['You\'re next after this one. And him. And him.', 'Just a tidy up, is it?', 'Who cut this last time? No, don\'t tell me.', 'Been away anywhere nice?'],
  fone: ['Cracked screen? Twenty minutes, thirty quid.', 'Every charger you\'ve ever lost is on that wall.', 'It\'s not dead, it\'s just been in rice too long.', 'Cases are two for a fiver.'],
  pub: ['What are you having?', 'Kitchen\'s closed. We\'ve got nuts.', 'Quiz is Tuesdays. The same team always wins.', 'That stool\'s got a history. Sit somewhere else.'],
  books: ['Take your time. Everyone else does.', 'Crime\'s at the back, romance is next to it.', 'It\'s organised by when I bought it.', 'Shh. No, I\'m joking. Nobody\'s in.'],
  cabs: ['Where to? It\'ll be ten minutes.', 'He\'s just round the corner. He\'s always just round the corner.', 'South of the river this time of night? You already are.', 'Cash or cash?'],
  cash: ['We buy gold, silver and stories.', 'That guitar\'s been here longer than I have.', 'I can do you a price. You won\'t like it.', 'Got the receipt? Didn\'t think so.'],
  saffron: ['Try the spice mix. My mum\'s recipe. Don\'t tell her.', 'Rice is by the sack or by the bigger sack.', 'Everything smells good in here. That\'s the point.', 'You cooking tonight? Good.'],
  tailor: ['Ready Thursday. Which Thursday, I couldn\'t say.', 'Trousers up, or stomach in?', 'We can get that stain out. Probably.', 'Lovely bit of cloth, that.'],
  records: ['Second-hand is on the left, third-hand is on the right.', 'That one skips, but only on the good song.', 'You\'ve got the look of someone who owns a turntable.', 'Have a dig. Everyone finds something.'],
  vape: ['Blue or red? They all taste blue.', 'It\'s called Mango Regret. Big seller.', 'Try not to do it in here, the alarm\'s touchy.'],
  fuel: ['Which pump? Four? There\'s nobody on four.', 'The coffee machine\'s fine. It\'s the coffee.', 'Mind the wet bit. It\'s been wet since Tuesday.', 'He\'s out there again, the fox. Never buys anything.', 'If you want the toilet, no.', 'That car on the corner? Been coming to collect it since March.'],
  shopper: ['I only came in for milk.', 'Is there a queue? I think I\'m the queue.', 'You go ahead, I\'m still deciding.', 'I\'ve been in here twenty minutes.'],
  doorman: ['Not tonight, boss.', 'Back of the queue. It\'s down there somewhere.', 'Those shoes? Go on then. No, wait. No.', 'Name on the list? What list?'],
  bouncer: ['Go on then. Mind the stairs.', 'You\'re on the list. Everyone\'s on the list.', 'In you go. Those shoes are your business.', 'It\'s down there. Follow the thumping.', 'The queue? They like queuing. Straight in.'],
  clubber: ['WHAT?', 'I SAID WHAT?', 'This one goes on for ages. It\'s great.', 'I only came down for the toilet.', 'My feet have gone. In a good way.', 'Is it still Friday?', 'They\'ve only got the one record. It\'s a good one, though.', 'I know the DJ. Well. I know his mum.'],
  drinker: ['Four quid for water. Four.', 'I\'m pacing myself. This is me pacing myself.', 'Have you tried the blue one? Don\'t.', 'I\'d dance, but I\'m holding this.', 'Someone\'s taken my coat. It wasn\'t mine either.', 'Is that Keith? Mind Keith.'],
  barstaff: ['What are you having? SPEAK UP.', 'We\'re out of the cold lager. There\'s the other one.', 'The blue one\'s three fifty. No, nobody knows.', 'Crisps? No. Never.', 'Glass back when you\'re done, love.'],
  dj: ['No requests.', 'I drove from Kettering for this.', 'Next one\'s much the same.', 'If you touch that fader I\'ll cry.', 'Mum needs the car back by two.'],
  queue: ['We\'ve been here an hour. It\'s moved once.', 'My mate\'s already inside. Allegedly.', 'Is it always this cold down here?', 'If he says no, we\'re getting chips.', 'I\'m not even that into dancing.'],
  sit: ['Just resting my feet.', 'Nice spot, this. Bit draughty.', 'I come here to think. Mostly about dinner.'],
  phone: ['Sorry, I\'m on the phone.', 'Hang on, there\'s someone here. No, I don\'t know them.', 'Can I call you back? No, not you.'],
  roof: ['Best view in London, and it\'s free.', 'You can see the whole city from up here.', 'Mind the edge.'],
  rain: ['It\'s only spitting.', 'Lovely weather for it.', 'I left my umbrella on the bus. Again.', 'Every time. Every time I get my hair done.'],
  street: ['Alright?', 'You lost? River\'s that way. Probably.', 'Last bus went ages ago. There\'s always another last bus.', 'Mind how you go.', 'Have you got the time? No? Me neither.', 'I\'m only popping out for a pint of milk.', 'Used to be a pub, that. Everything used to be a pub.', 'They\'ve dug that road up three times this year.', 'Evening.', 'You haven\'t seen a little white dog, have you?', 'Rent\'s gone up again. View\'s stayed the same.', 'Do I know you from somewhere?', 'If you\'re going past the shop, get us a loaf.', 'Trains are off. Something about a leaf.', 'I\'ve lived here thirty years and I still take the wrong turning.', 'It\'s quicker through the estate.', 'Tower Bridge? Follow the river, you can\'t miss it.', 'Cheer up, it\'s nearly Friday.', 'Careful, the pavement\'s uneven there. Ask my knee.', 'Can\'t stop, I\'ve left something in the oven.'],
  bye: ['Right, I\'d better get on.', 'Anyway. Nice talking to you.', 'You still here?', 'Go on, off you go.'],
};
const CSS = '#say{left:50%;bottom:13vh;transform:translateX(-50%);max-width:min(640px,86vw);text-align:center;font:600 clamp(17px,2.1vw,24px)/1.35 Inter,system-ui,sans-serif;color:#f2eee6;text-shadow:2px 0 0 #000,-2px 0 0 #000,0 2px 0 #000,0 -2px 0 #000,2px 2px 0 #000,-2px 2px 0 #000,0 0 10px rgba(0,0,0,.7);opacity:0;transition:opacity .15s}#act{left:50%;bottom:8vh;transform:translateX(-50%);font:600 13px/1 Inter,system-ui,sans-serif;color:#f2eee6;background:rgba(0,0,0,.6);padding:8px 12px;opacity:0;transition:opacity .15s}#act b{color:#140c02;background:#ffb347;padding:2px 7px;margin-right:7px}#say.on,#act.on{opacity:1}body.touch #act{display:none!important}body.touch.playing #tF:not(.on){display:none}#tF{border-color:#ffb347!important}@media(max-width:700px){#say{bottom:34vh;font-size:18px}#act{bottom:29vh}}';

// the people in the scenes from the London video (scenes.js)
Object.assign(SAY, {
  at_park: ['Four quid for a deckchair. I am not getting up till I have had my four quid.', 'Mind the rug.', 'That swan has been looking at my sandwich.', 'Technically I am in a meeting.', 'Best view in London, and we only came for the shade.', 'It said rain. It always says rain.'],
  at_pub: ['I said one. That was three ago.', 'Do not mention work. We have been out here an hour mentioning work.', 'Whose round is it? Exactly.', 'My train is at ten past. There is always another ten past.', 'You cannot get a seat, so we have called it standing.', 'Seven pound twenty. For that. Look at it.'],
  at_phone: ['Has anyone ever made a call from one of these?', 'Do not go in. Trust me.', 'Is the clock in? Get the clock in.', 'One more. Your eyes were shut.', 'We walked all this way for a phone box.'],
});
export class Talk {
  constructor() {
    const el = (id, tag = 'div', c = 'hud') => { const e = document.createElement(tag); e.id = id; e.className = c; document.body.appendChild(e); return e; };
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); this.say = el('say'); this.say.setAttribute('aria-live', 'polite'); this.act = el('act'); this.act.innerHTML = '<b>F</b>talk';
    this.btn = el('tF', 'button', 'tbtn'); this.btn.textContent = 'Talk'; this.bag = {}; this.who = null; this.near = null; this.left = 0; this.t = 0;
  }
  // who is standing in front of you, close enough, with no wall between
  find(me, list, phys) {
    const fx = -Math.sin(me.yaw), fz = -Math.cos(me.yaw); let best = null, m = .55;
    for (const p of list) { if (p.isPlayer || p.att || p.out || !p.visible) continue; const dx = p.pos.x - me.x, dz = p.pos.z - me.z, d = Math.hypot(dx, dz); if (d > (p.role && SAY[p.role] ? COUNTER : REACH) || d < .1 || Math.abs(p.pos.y - me.y) > .9) continue; const f = (dx * fx + dz * fz) / d, s = f - d * .08; if (f > .7 && s > m) { let wall = false; for (let k = .25; k < .9 && !wall; k += .15) wall = phys.solidAt(me.x + dx * k, me.y + 1.5, me.z + dz * k); if (!wall) { best = p; m = s; } } }
    return best;
  }
  kind(p, list, rain) {
    if (p.role && SAY[p.role]) return p.role; if (p.scene) return 'at_' + p.scene; if (p.name === 'doorman') return 'doorman'; if (p.pose === 'phone') return 'phone'; if (p.pose === 'sit') return 'sit'; if (p.pos.y > 3) return 'roof';
    if (!p.walk && list.some(o => o.name === 'doorman' && Math.hypot(o.pos.x - p.pos.x, o.pos.z - p.pos.z) < 14)) return 'queue'; return rain && Math.random() < .5 ? 'rain' : 'street';
  }
  line(k) { let b = this.bag[k]; if (!b?.length) { b = this.bag[k] = SAY[k].map((_, i) => i); for (let i = b.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [b[i], b[j]] = [b[j], b[i]]; } if (b.length > 1 && b[b.length - 1] === this.last?.[k]) b.reverse(); } const i = b.pop(); (this.last ||= {})[k] = i; return SAY[k][i]; }   // every line once before any comes round again
  press(me, list, rain) {
    const p = this.near; if (!p) return null; p.said = p.saidAt > this.t - 40 ? (p.said || 0) + 1 : 1; p.saidAt = this.t; const s = this.line(p.said % 5 === 4 ? 'bye' : this.kind(p, list, rain));
    if (this.who && this.who !== p) this.drop(); this.who = p; this.left = 1.6 + s.length * .055; this.say.textContent = s; this.say.classList.add('on'); p.talk = me; if (!p.walk && ['stand', 'pocket'].includes(p.pose)) { p.was = p.pose; p.pose = 'talk'; } return s;
  }
  drop() { const p = this.who; if (!p) return; p.talk = null; if (p.was) { p.pose = p.was; p.was = null; } this.who = null; this.say.classList.remove('on'); }
  // alt: something else F does here (choosing a train), or nothing
  update(dt, me, list, phys, on, alt) {
    this.t += dt; if (this.who) { this.left -= dt; const p = this.who; if (this.left <= 0 || !on || p.out || !p.visible || Math.hypot(p.pos.x - me.x, p.pos.z - me.z) > 5) this.drop(); }
    if ((this.tick = (this.tick || 0) - dt) > 0) return; this.tick = .12; const n = on ? this.find(me, list, phys) : null; if (n !== this.near) { this.near = n; } const w = n ? 'talk' : on && alt || ''; if (w && w !== this.word) { this.word = w; this.act.lastChild.nodeValue = w; this.btn.textContent = n ? 'Talk' : 'Train'; } this.act.classList.toggle('on', !!w && !this.who); this.btn.classList.toggle('on', !!w);
  }
}
// called for everyone each frame, after they have moved: whoever is being spoken to stands still and faces you, then goes back to what they were doing
export function heed(p, dt) {
  if (p.talk) { p.turned = 1; if (p.walk) { p.sp = p.held = 0; p.wait = .35; p.swing -= p.swing * Math.min(1, dt * 7); } if (['sit', 'ride', 'pillion', 'lounge', 'cross', 'deck'].includes(p.pose)) return; p.yaw += wrap(Math.atan2(p.talk.x - p.pos.x, p.talk.z - p.pos.z) - p.yaw) * Math.min(1, dt * 8); }
  else if (p.turned && !p.walk) { const d = wrap(p.home.yaw - p.yaw); p.yaw += d * Math.min(1, dt * 4); if (Math.abs(d) < .01) { p.yaw = p.home.yaw; p.turned = 0; } }
}
