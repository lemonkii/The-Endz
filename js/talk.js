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
  bistro: ['Table for one? Brave.', 'The soup of the day is yesterday\'s. We\'re very honest here.', 'Kitchen closes at ten. The chef closes at nine.', 'The fish is good. I\'ve not had it, but it looks calm.'],
  sarnie: ['White or brown? Think of it as a personality test.', 'Crusts off is a pound. It\'s the principle.', 'That one\'s egg. That one\'s also egg.', 'You want it toasted? Everyone wants it toasted.'],
  brew: ['It\'s a flat white. No, I don\'t know why either.', 'Name for the cup? I\'ll spell it wrong either way.', 'The beans are from Peru. The milk\'s from Kent.', 'There\'s no wifi. We tell people to talk. They leave.'],
  firm: ['Do you have an appointment? Nobody ever has an appointment.', 'He\'s in a meeting. He\'s always in a meeting.', 'What do we do? Mostly we circle back.', 'Take a seat. Not that one, that\'s for clients.'],
  bar: ['The usual? You\'ve never been in. It\'s just what we say.', 'That one\'s got smoke in it. On purpose.', 'Small plates. Large bill. It\'s on the sign.', 'Happy hour finished. You can tell by looking.'],
  pizza: ['Twelve inches. We measured.', 'The oven\'s been on since 1988.', 'Pineapple? I\'ll have to ask my nan.', 'It\'ll be ten minutes. Garlic bread\'ll be nine.'],
  hotel: ['Checking in, or just checking?', 'Breakfast is seven till ten. The toaster has its own hours.', 'It has a river view if you lean.', 'Lift\'s out. Think of it as a gym.'],
  boutique: ['That\'s the new season. I couldn\'t tell you which one.', 'It\'s meant to look like that.', 'Fitting room\'s behind the curtain. Mind the bucket.', 'That\'s one size. Not yours, but it\'s one size.'],
  bakery: ['Croissants are fresh. Doughnuts are experienced.', 'Last sausage roll. No pressure.', 'It\'s sourdough. It\'s been cross for days.', 'My daughters? No, I\'m the daughter. They\'re the crumbs.'],
  sushi: ['It\'s supposed to be raw. We had a complaint.', 'The cat waves at everyone. Don\'t read into it.', 'That\'s wasabi, not guacamole. People have cried.', 'Fork\'s fifty pence.'],
  burger: ['Single, double or ill-advised?', 'Yes, that\'s a joke on the sign. No, he won\'t change it.', 'Extra pickle? You\'ve got a pickle face.', 'Napkins are free. You\'ll want nine.'],
  chemist: ['Is it for you, or for a friend?', 'One in the morning, one at night. Same as the sign says.', 'Prescription\'s twenty minutes. It\'s in a bag, but it\'s twenty minutes.', 'Have you tried sitting down?'],
  jewel: ['Is it an anniversary or an apology?', 'That one\'s eighteen carat. That one\'s a carrot.', 'We can make it bigger. We can\'t make her say yes.', 'Please don\'t lean on the glass. It\'s worth more than the ring.'],
  gallery: ['Take your time. It isn\'t going to move.', 'It\'s about loss. We lost the other half.', 'The gnome? Forty thousand.', 'That\'s not art, that\'s the fuse box.'],
  curry: ['Hot, very hot, or tell-your-family?', 'The korma\'s for my mother-in-law. And you, maybe.', 'Popadoms? Course you do.', 'Lager\'s cold. You\'ll be glad.'],
  bikes: ['It\'s not your brakes. It\'s your bravery.', 'I can fix that. I can\'t look at it, but I can fix it.', 'You want a lock with that? You want two.', 'Someone\'ll nick the saddle. It\'s how they say hello.'],
  super: ['Unexpected item. It\'s usually the person.', 'Meal deal\'s a drink, a main and a disappointment.', 'Got a card? No? You wouldn\'t have the points anyway.', 'It says baskets only. That\'s a basket, is it?'],
  salon: ['Going anywhere nice? No? Same.', 'Pick a colour. Not that one, that\'s mine.', 'Hold still. I said still.', 'She never. She did? She never.'],
  optic: ['Better with one, or two? One. Or two?', 'Read the bottom line. No, that\'s the skirting board.', 'They suit you. They\'d suit anybody, they\'re glasses.', 'The till\'s over here, love. Over here.'],
  bank: ['We\'re closing this branch. We\'re closing all of them.', 'Have you got ID? Has it got ID?', 'The pen\'s on a chain because of last time.', 'You can do that online. I can\'t, but you can.'],
  bookie: ['He\'s never lost at Kempton. He\'s never run at Kempton.', 'Pencils are free. That\'s where it ends.', 'It\'s a sure thing. They\'re all a sure thing.', 'Two-fifteen\'s gone. It went at two-fifteen.'],
  hardware: ['What size? Bring the old one in. Everyone says that, nobody does.', 'It\'s in the third drawer. Of one of these.', 'You\'ll want two of those. You\'ll drop one.', 'That\'s not a job for tape. Well.'],
  charity: ['It\'s two pounds. It was somebody\'s favourite.', 'We can\'t take a piano. We had a sign made.', 'That jigsaw\'s got most of it.', 'Everything in here\'s been loved. Some of it too much.'],
  moto: ['She\'ll do sixty. Downhill. With the wind.', 'One previous owner. He doesn\'t talk about it.', 'That noise is normal. That noise isn\'t.', 'Helmet\'s extra. Get the helmet.'],
  shoes: ['They\'ll give. Or you will.', 'What size are you? What size were you?', 'New heels, ten minutes. Sit there and hop.', 'That\'s the left. We\'re looking for the right.'],
  butcher: ['Bit of rump? Watch your tone.', 'They\'re pork and leek. More leek than pork, he was in a hurry.', 'Bone in or bone out? It\'s all the same to him.', 'I\'ll throw in some dripping. Not literally.'],
  florist: ['What did you do?', 'Lilies say sorry. Roses say very sorry.', 'Don\'t water that one, it\'s plastic. We don\'t like to tell people.', 'They\'ll last a week. Will you?'],
  estate: ['It\'s compact. You can cook from the bath.', 'Up and coming. It\'s been coming since 1994.', 'There\'s a garden. It belongs to someone else.', 'We\'ve had a lot of interest. Mostly from damp.'],
  gym: ['Joining? Starting Monday? Everyone\'s starting Monday.', 'That machine\'s for your back. Or your front. There\'s a picture.', 'You can cancel any time. In person. In Hull.', 'Wipe it down. Not with your vest.'],
  copy: ['It\'s not jammed. It\'s resting.', 'Colour or black and white? It\'ll come out green.', 'Tray two. It\'s always tray two.', 'Double-sided? Look at you.'],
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
  trader: ['Pound a bowl. Do not ask what is in the bowl.', 'Everything must go. Including me, at four.', 'It is not a copy. It is a tribute.', 'Feel that. Quality. Do not feel it that much.', 'I have been on this pitch nineteen years. It has rained for eighteen.', 'Cash is quicker. Card is fine. Staring is free.'],
  cook: ['Mild, hot, or are you showing off?', 'Two minutes. Market minutes.', 'It comes with salad. The salad is not optional.', 'One spoon each. We learned that the hard way.', 'Last portion. It is always the last portion.'],
  bookman: ['All books three pounds. The endings are included, mostly.', 'If it rains we go under the bridge. We are already under the bridge.', 'That one is signed. Not by the author.', 'You break the spine, you marry it.'],
  statue: ['...', '...', '(barely moving its lips) Coins. Hat. Thank you.', '(through its teeth) My nose has been itching since noon.', '...', '(whispering) Is he still there, the pigeon?'],
  busker: ['Any requests? No, not that one.', 'I know four songs. You are hearing the good one.', 'This next one is about a delayed train.', 'Tell your friends. Tell them to bring change.'],
  at_stall: ['I came for an onion. I have bought a lamp.', 'Is it real? Does it matter?', 'He says it is a tenner. I am letting the silence work.', 'Lower Marsh at lunchtime. You cannot beat it. You cannot move in it either.'],
  at_food: ['The queue is the marinade.', 'I have had the cheese toastie. I may lie down.', 'Fourteen stalls and we always get the same thing.', 'It is eight pounds but you can see the river. Nearly.'],
  at_books: ['I am only looking. I said that three books ago.', 'Somebody has written in this one. They were furious.', 'It smells like my grandad. I am buying it.'],
  at_watch: ['Has it moved? I think it moved.', 'He has not blinked since we got here.', 'I gave a pound. I want to see a pound of moving.', 'Lovely spot, this. Mind the pigeons.'],
  at_skate: ['Mind out.', 'Been trying that one since I was twelve. I am thirty-four.', 'Nah, the ledge moved.'],
  at_wharf: ['One drink, I said. By the river, I said.', 'You get a breeze off the water. And a smell.'],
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
