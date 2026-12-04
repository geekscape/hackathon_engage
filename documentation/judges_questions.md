# Project Engage: Judges' questions

Four minutes of questions follow the pitch. Each answer is one or two
sentences. Answers marked [confirm] depend on what the demonstration
does by 2 pm.

## Raised by the team

**How will the software be run locally?**
The speech and note-tidying models are small enough for a phone or a
low-cost home hub. Today they run on a laptop. Nothing Alice says
needs to leave her home unless she shares it. [confirm]

**How hard is it to install the hardware?**
No hardware is needed: the phone or desktop page does everything.
Families who want an Ember choose something easy to use at a price
point that suits them, such as a Philips Hue or Ikea smart light,
which pairs in minutes.

**What if the person is also visually or physically impaired?**
A light is only one choice. Home automation offers many others: speech
and sound for someone with low vision, one large button for someone
with limited movement. The check-in adapts to the person.

## Anticipated

**Where is the data stored, and who can see it?**
The private log belongs to the Patient. Family and friends see only
what the Patient chooses to share, one item at a time.

**What if Alice does not answer Bob's check-in?**
Nothing is shared and nothing is inferred. Engage is not emergency
support and does not raise alarms. Bob can call, as he would today.

**Can Bob's check-ins become pressure on Alice?**
Alice controls who can reach her Ember and when, including quiet
hours. A check-in is an invitation, not a demand. [design intent, not
built]

**What if the speech recognition gets it wrong?**
The note is always editable, and Alice reviews it before anything is
shared. The one-button check-in needs no speech.

**Does the AI interpret symptoms?**
No. It tidies Alice's own words into a short note. It does not
diagnose or recommend treatment.

**Is AI necessary?**
No. The one-button check-in and the shared signal work without it. AI
only makes the spoken note shorter and clearer.

**What does it cost to run?**
Local processing means no cloud fee for each check-in. The optional
hardware is an off-the-shelf consumer device.

**Who pays for the hardware?**
It is optional. The idea is a gift from family and friends, not a
purchase by the Patient.

**How does this fit the existing SafeTrase app?**
It is the proposed wellbeing feature plus an optional companion in the
home. The pages follow the SafeTrase design: plain language, readable
contrast, large touch targets.

**Why a device, when everyone has a phone?**
On a tough day the phone is the barrier. Something already in the room
asks nothing of the person: no unlocking, no finding the app, no
reading.

**Is the Ember visible to visitors?**
It shows symbols and colour, not text or health details. Alice chooses
what it shows.

**What did you build today, and what is mocked?**
[confirm at 2 pm: list what is live and what is simulated]

**What technology is it built on?**
Only if asked: Aiko Services, an open-source framework for distributed
Pipelines and Actors that runs at the edge, with a Streamlit web page.
