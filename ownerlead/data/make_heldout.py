"""Generates data/heldout.json: 30 NEW synthetic listings written after the first set, never used for tuning.
ALL DATA IS SYNTHETIC: invented names, 555-02xx phones."""
import json, pathlib

R = [
 # owner (11)
 ("Mum's old house, quick sale", "Selling my late mother's house myself. I'm the homeowner and I know every corner of it. Text me for a viewing.", 205000, 62, True, "owner"),
 ("Two-bed with sea breeze", "I own this apartment and have decided to sell it without a middleman. Private sale, reasonable offers considered.", 178000, 19, False, "owner"),
 ("Bungalow, big mango tree", "Direct from the homeowner. We moved abroad and are selling our house. Title documents ready.", 240000, 88, True, "owner"),
 ("Garage conversion included", "Our house, our price. Selling it ourselves, no agency fee added. Call after 6pm.", 333000, 31, False, "owner"),
 ("Starter home, owner financing", "As the owner, I can offer instalments to the right buyer. I'm selling this house myself.", 150000, 47, False, "owner"),
 ("Hillside cottage", "We lived here for 20 years and are now selling it ourselves. No agents or brokers, please.", 287000, 13, False, "owner"),
 ("Bright studio, owner here", "Owner here, selling my studio flat privately. Happy to share the survey report.", 96000, 8, False, "owner"),
 ("Family compound for sale", "Selling our family compound ourselves. Serious buyers only, we won't deal with agencies.", 460000, 74, True, "owner"),
 ("Renovated terrace", "I renovated this terrace myself and now I'm selling it directly. Ask me anything about the work.", 224000, 26, False, "owner"),
 ("Corner shop with flat above", "Selling my own property privately; I am the registered owner. Viewing by appointment.", 380000, 58, False, "owner"),
 ("Quiet semi-detached", "My husband and I are selling our home ourselves. We haven't listed it with anyone.", 265000, 37, False, "owner"),
 # agent (11)
 ("Elegant townhouse", "Offered by Crestview Properties. Our consultants are available daily. Licence no. 40211.", 540000, 9, False, "agent"),
 ("Garden apartment", "Contact our sales office for a private viewing. Marketed exclusively by Bayside Estates.", 215000, 33, False, "agent"),
 ("Prime plot with house", "Instructed by the vendor. Reference PX-3382. Arrange a viewing through our branch.", 310000, 51, False, "agent"),
 ("Modern duplex", "Listing presented by Ana Ruiz, senior sales associate at Orchard Group. Call the agency to book.", 420000, 12, False, "agent"),
 ("Waterside flat", "Joint sole agents. Our negotiators handle all offers. Fees payable by the buyer as per agency terms.", 305000, 66, True, "agent"),
 ("Executive villa", "Another fine property from the Meridian portfolio. Let our advisors guide you.", 780000, 20, False, "agent"),
 ("Investor flat, tenanted", "Managed and sold by Lakeshore Lettings & Sales. Rent statement available from our office.", 130000, 44, False, "agent"),
 ("Spacious family home", "On the market with Pinegate Homes. Our valuer inspected the property last week.", 355000, 28, False, "agent"),
 ("Renovation opportunity", "Sale handled on behalf of the owners by our auction team. Registration deposit required.", 118000, 70, True, "agent"),
 ("Coastal retreat", "Exclusive instruction. Book a tour with a member of the Harbourlight team. Reference HL-901.", 495000, 15, False, "agent"),
 ("Smart 1-bed near station", "For viewings please call the office on the number below and quote the agency reference.", 162000, 39, False, "agent"),
 # unclear (8)
 ("Lovely home", "Nice neighbourhood, three bedrooms, ready now. Message for details.", 270000, 21, False, "unclear"),
 ("Quick sale needed", "Must sell this month. Any reasonable offer considered. Serious callers only.", 190000, 57, True, "unclear"),
 ("Great location", "Walking distance to everything. Fresh paint, new tiles. Contact us.", 235000, 10, False, "unclear"),
 ("Property available", "Four bedrooms with a large yard. Price negotiable. Call to arrange a viewing.", 310000, 43, False, "unclear"),
 ("Don't miss out", "One of the best deals in the area. Genuine buyers welcome, serious enquiries only.", 175000, 29, False, "unclear"),
 ("House with potential", "Needs some work but the structure is sound. Reach out for the address.", 125000, 36, False, "unclear"),
 ("Bright and airy", "Open-plan living, south-facing garden, quiet street. Enquire now.", 298000, 17, False, "unclear"),
 ("Opportunity knocks", "Priced below market. Cash only. First come, first served.", 88000, 49, True, "unclear"),
]
FIRST = ["Abel","Nora","Idris","Pia","Joel","Wanjiru","Teo","Rhea","Sven","Lola","Matteo","Hana","Kofi","Elif","Rui",
         "Dara","Otto","Maren","Jin","Bola","Cato","Iris","Seun","Vik","Alma","Tito","Neve","Lars","Yara","Pim"]
CITIES = ["Riverton", "Oakfield", "Pinecrest"]
out = [dict(id=f"T{i+1:03d}", city=CITIES[i % 3], title=t, description=d, price=p, days_listed=days,
            price_reduced=red, contact_name=f"{FIRST[i]} Example", contact_phone=f"555-02{i:02d}", label=lab)
       for i, (t, d, p, days, red, lab) in enumerate(R)]
pathlib.Path(__file__).with_name("heldout.json").write_text(json.dumps(out, indent=2))
print(len(out), {k: sum(1 for x in out if x['label']==k) for k in ('owner','agent','unclear')})
