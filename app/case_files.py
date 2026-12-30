"""Story layer. Key = scenario story in generator.py.
Value = (case name, opening, behaviour witness, identity witness, payee witness)."""

CASE_FILES = {
 "A regular monthly grocery payment.": ("The Month-End Basket", "{a} leaves a quiet household account. Routine, or is someone hiding behind routine?",
  "Her son says, 'Mum does her shopping herself.'", "Her phone never left her handbag.", "The shopkeeper says he knows many customers by face."),
 "The customer paid the monthly electricity bill.": ("Lights Out Warning", "An SMS said the power would be cut tonight. Minutes later, {a} is on its way.",
  "He hates paying late.", "He paid while sitting at home.", "Scammers often pose as the electricity office."),
 "The customer sent the usual rent to the landlord.": ("The Landlord's Message", "{a} is going out as rent. Someone mentions that the landlord 'changed his number'.",
  "He is very careful around rent day.", "He used his own phone at home.", "The landlord is not answering calls."),
 "The customer paid a school fee instalment.": ("Last Date for Fees", "{a} is being paid to a school account on the final day. A parent's duty, or a fake fee notice?",
  "Her daughter reminded her at breakfast.", "She paid during her lunch break.", "A fake fee circular was going around town."),
 "The account was taken over after the password was stolen.": ("The Sleeping Owner", "While the owner should be asleep, {a} starts moving out.",
  "His wife says he went to bed early.", "Someone signed in from far away.", "Nobody in the family knows this receiver."),
 "A stolen phone was used to empty the wallet.": ("The Crowded Bus", "A man got off a crowded bus. Soon after, {a} is leaving his wallet.",
  "He rarely makes payments back to back.", "His family cannot reach his number.", "The money is going to a wallet, not a shop."),
 "A cloned card was used from another city.": ("Two Places at Once", "The customer says she is home. Her card is busy buying worth {a} in another city.",
  "She mostly shops near her house.", "The purchase is far from where she lives.", "The goods are easy to resell."),
 "A phishing link captured the login details.": ("The Reward Link", "A 'claim your reward' link was opened yesterday. Today {a} is leaving the account.",
  "He loves cashback offers.", "The login does not look like his usual one.", "No invoice exists for this payment."),
 "The customer was really travelling and booked a trip.": ("The Sudden Journey", "{a} is being spent from a new device, far from home.",
  "Friends say he has been talking about a holiday.", "He is nowhere near his usual area.", "The money is going to a travel company."),
 "A family medical emergency needed an urgent payment.": ("Call From the Night Ward", "{a} is being rushed out of savings at an odd hour.",
  "She never touches her savings.", "She is logging in from another town.", "The receiver calls itself a hospital."),
 "The customer bought a new phone and shopped for a wedding.": ("Midnight Wedding Gift", "{a} is leaving the account in a hurry. A family wedding is days away... or has someone got her phone?",
  "Her niece is getting married this week.", "Someone tried to log in more than once.", "The money is going to a jeweller."),
 "A caller tricked the customer into paying a scammer.": ("The Urgent Caller", "Everything looks normal, but {a} is going to someone brand new.",
  "He sounded worried at home today.", "It is his own phone, in his own house.", "Nobody has paid this person from this account before."),
 "A fake customer care agent asked for a refund fee.": ("The Refund Promise", "He is waiting for a refund, yet {a} is going out instead.",
  "He complained about a failed order today.", "It is his usual phone.", "The receiver calls itself a support desk."),
 "A shop QR code was replaced with a scammer's code.": ("The Sticker on the Counter", "A small payment of {a} at a familiar shop. Too small to worry about?",
  "She buys from this market often.", "She is right where she usually is.", "The name on the screen is not the shop's board."),
 "Auto-debit for a yearly cloud storage renewal.": ("The Silent Debit", "{a} leaves without anyone pressing Pay.",
  "He says, 'I did not send anything today.'", "No unusual activity on his phone.", "The receiver is a subscription desk."),
 "Late-night Rs 1.8L UPI transfer right after a SIM swap.": ("No Signal", "Her phone lost network in the evening. At night, {a} begins to move.",
  "She never sends large sums at night.", "Her old SIM has stopped working.", "The UPI ID was unknown to the family."),
 "Coordinated refund-ring payout during a flash sale.": ("The Flash Sale Rush", "A big sale is on, and {a} is being paid out in the chaos.",
  "The account placed many orders very quickly.", "The device details keep changing.", "Many refunds are being claimed here."),
 "Salary-day NEFT from an old dormant account for a wedding hall.": ("The Forgotten Account", "An account silent for months wakes up and sends {a}.",
  "His salary arrived this morning.", "He is using a new device.", "The receiver is a banquet hall."),
 "Fake KYC link tricked the user into approving a collect request.": ("Verify or Be Blocked", "'Complete KYC today or lose your account.' Soon {a} is approved.",
  "She was afraid of losing her account.", "It is her own phone.", "This was a request to collect money, raised by the receiver."),
}


def add_story(card):
    """Return (case name, opening, card with one story piece per panel)."""
    case = CASE_FILES.get(card["story"])
    if case is None:
        return card["title"], "", card
    name, opening, behaviour, identity, payee = case
    txn, amount = card["title"].split(" | ")
    card = dict(card,
                behaviour=[behaviour] + card["behaviour"],
                identity=[identity] + card["identity"],
                payee=[payee] + card["payee"])
    return f"Case: {name} ({txn})", opening.format(a=amount), card