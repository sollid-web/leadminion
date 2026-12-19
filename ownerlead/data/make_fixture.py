"""Generates data/listings.json. ALL DATA IS SYNTHETIC: invented names, 555-01xx phones."""
import json, pathlib

# (title, description, price, days, reduced, label)
R = [
 ("3BR ranch, quiet street", "We are selling our family home of 12 years. By owner, no agents please. Call or text anytime.", 310000, 41, False, "owner"),
 ("Renovated condo near park", "FSBO. I bought this unit in 2019 and renovated the kitchen. Showings after 5pm.", 185000, 12, False, "owner"),
 ("Corner lot house, price cut", "My home must go. Price reduced twice. No realtors, serious buyers only.", 265000, 78, True, "owner"),
 ("Cozy 2BR bungalow", "I am selling because of a job move. Direct from the owner, flexible on closing.", 199000, 5, False, "owner"),
 ("Family house with garden", "Our family outgrew it. Selling by owner. A realtor friend said the price is fair, but we prefer to sell ourselves.", 342000, 55, False, "owner"),
 ("Lake view cabin", "Sold by owner. Cash or conventional. Photos on request, I will reply within a day.", 228000, 90, True, "owner"),
 ("Starter home needs TLC", "We are selling this as-is after inheriting it. Owner contact only, no agents.", 120000, 33, False, "owner"),
 ("Duplex, live in one side", "My home and rental income. I am selling to downsize. Private sale.", 410000, 21, False, "owner"),
 ("New roof, big yard", "FSBO, motivated. Drop the price again this week. Call the owner directly.", 238000, 64, True, "owner"),
 ("Townhouse close to transit", "I bought this new and never moved in, so I am selling. By owner.", 295000, 9, False, "owner"),
 ("Farmhouse on 2 acres", "Our family farmhouse. We are selling, no brokers. Well and septic checked last year.", 350000, 70, False, "owner"),
 ("Garden flat, ground floor", "Owner here. I am selling my flat myself to avoid fees. Viewings by appointment.", 142000, 27, False, "owner"),
 ("Luxury 4BR in gated community", "Presented by Northgate Realty. Licensed listing agent available for private tours. MLS# 88421.", 689000, 14, False, "agent"),
 ("Bright condo, top floor", "Our team at Harbor Brokerage will walk you through. DRE# 0192233. Open house hosted by our team Sunday.", 255000, 30, False, "agent"),
 ("Investor special, 3 units", "Broker-owned portfolio listing. Realtor on site. Call the listing agent for the rent roll.", 520000, 48, False, "agent"),
 ("Charming Victorian", "Listed by Summit Realty. Licensed and bonded. Contact our team for disclosures.", 445000, 6, False, "agent"),
 ("Modern loft downtown", "Contact the listing agent. MLS# 77310. Brokerage open Saturday.", 330000, 18, False, "agent"),
 ("Hilltop family home", "Realtor-represented sale. Our team handles all showings.", 399000, 85, True, "agent"),
 ("Fixer upper, great bones", "Seller motivated, no commission games, call now! Ask for Dana at the office.", 158000, 40, False, "agent"),
 ("Estate sale, all offers", "The owner's representative is handling the sale. Direct inquiries to our firm.", 275000, 52, False, "agent"),
 ("Sunny 3BR split level", "Just listed! Showings with licensed agent, DRE# 0187712. Brokerage fees apply.", 289000, 3, False, "agent"),
 ("Waterfront condo", "My team and I are pleased to present this unit. Broker on duty daily.", 575000, 22, False, "agent"),
 ("Price reduced cottage", "Listing agent says: motivated owner, call the brokerage for a private showing.", 214000, 71, True, "agent"),
 ("Quiet cul-de-sac gem", "Realty group exclusive. Our team, MLS# 66120. Schedule a tour today.", 372000, 11, False, "agent"),
 ("Must see, great deal", "Great house, call today. Serious inquiries only.", 205000, 25, False, "unclear"),
 ("Home for sale", "Beautiful house in a nice area. Contact for details.", 260000, 8, False, "unclear"),
 ("Spacious 4BR", "Well maintained, lots of light, new floors. Message me to see it.", 330000, 60, False, "unclear"),
 ("Investment opportunity", "Priced to sell. Cash buyers welcome. Call for the address.", 99000, 35, False, "unclear"),
 ("Family-friendly neighborhood", "Close to schools and shops. Open to offers. Reach out any time.", 248000, 44, False, "unclear"),
 ("Needs nothing, move in", "Clean, bright, fully updated. Serious buyers contact me.", 315000, 16, False, "unclear"),
]
FIRST = ["Maya","Tom","Ines","Raj","Lena","Omar","Cleo","Ben","Yuki","Sara","Dev","Nia","Pablo","Greta","Ivo",
         "Tara","Milo","Zoe","Hugo","Ada","Finn","Rosa","Kai","Lucy","Aron","Bea","Eli","Mona","Noel","Vera"]
CITIES = ["Riverton", "Oakfield", "Pinecrest"]
out = []
for i, (t, d, p, days, red, lab) in enumerate(R):
    out.append(dict(id=f"L{i+1:03d}", city=CITIES[i % 3], title=t, description=d, price=p,
                    days_listed=days, price_reduced=red, contact_name=f"{FIRST[i]} Example",
                    contact_phone=f"555-01{i:02d}", label=lab))
pathlib.Path(__file__).with_name("listings.json").write_text(json.dumps(out, indent=2))
print(len(out), {k: sum(1 for x in out if x['label']==k) for k in ('owner','agent','unclear')})
