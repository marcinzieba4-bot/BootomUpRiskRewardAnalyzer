"""Dated business-risk interpretations and the 10-K language behind each one.

The paragraphs explain the fixed durability and risk choices. None changes
a scoring weight or assumption. Each reading expires with the next 10-K.
"""
READINGS = {
    2006: (
        "fees paid by clients and commissions paid out of premiums",
        "the elimination of market service agreements with insurers",
        "Client fees and premium commissions support the broker, but the loss of market service agreements "
        "shows how a change in permitted compensation can reduce revenue."),
    2007: (
        "have not stopped using market service arrangements, and thus may have greater pricing flexibility",
        "We have no control over premium rates",
        "Some smaller brokers can undercut fees by retaining market service arrangements. A decline in premiums "
        "can also shrink commissions even if clients renew."),
    2008: (
        "reduce demand for our services or depress pricing of those services",
        "market and service their insurance products without the assistance of brokers or agents",
        "Clients can spend less on advice in a downturn. Insurance companies selling directly can also bypass "
        "the broker, especially on simpler policies."),
    2009: (
        "greater willingness on the part of corporations to “self-insure;”",
        "capital markets-based solutions to traditional insurance and reinsurance needs",
        "A shift to self-insurance or capital market alternatives can reduce premiums placed. Clients may still "
        "need advice on which risks to retain."),
    2010: (
        "high client retention over the past two years",
        "greater willingness on the part of corporations to “self-insure;”",
        "Guy Carpenter reported high client retention over two years. A shift to self-insurance "
        "could still reduce commission income."),
    2011: (
        "driven by higher retention rates and new business development",
        "a 4% increase from acquisitions and a 2% increase resulting from the impact of foreign currency translation",
        "Marsh credited retention and new business for underlying growth. Acquisitions and currency "
        "also lifted reported revenue, so the headline gain overstates growth from existing operations."),
    2012: (
        "regulatory deadlines, policy renewals and other timing factors",
        "growing availability of alternative methods for clients to meet their risk-protection needs",
        "Renewal dates and regulatory deadlines create repeat demand but concentrate work in certain quarters. "
        "Clients have other ways to finance risk."),
    2013: (
        "changes in their assets, property values, sales or number of employees",
        "the use of so-called “captive” insurers",
        "A client with fewer employees or less property to insure can cut coverage at renewal. "
        "A captive insurer can also retain risk that once earned a placement commission."),
    2014: (
        "exposed to foreign exchange fluctuations is approximately 55% of total revenue",
        "the largest amount of revenue from renewals for the Risk & Insurance segment occurs in the first quarter",
        "Continental European renewals peak in the first quarter. With about 55% of revenue exposed to "
        "exchange rates, currency can obscure the trend in client demand."),
    2015: (
        "the threat of digital disruption and other technological change",
        "a portion of our work is project-based",
        "The company flags digital competition. Policy renewals bring repeat work, while project teams "
        "must keep winning assignments even as clients gain access to new tools."),
    2016: (
        "traditional players through disintermediation as well as from new entrants",
        "a portion of our work is project-based",
        "Established providers and new entrants can reach clients directly. The risk is greatest where "
        "a client can compare prices easily or replace a single project."),
    2017: (
        'new entrants, such as technology companies, "Insurtech" start-up companies',
        "including artificial intelligence (AI) and blockchain",
        "The filing names insurance technology start-ups and artificial intelligence. Clients who compare "
        "standard policies online may pay lower fees, while complex placements still require negotiation."),
    2018: (
        "risks related to our proposed acquisition of JLT",
        "such as insurers, through disintermediation",
        "The JLT proposal raised execution risk. More scale can help negotiate placements, but insurers "
        "can still sell simpler coverage directly."),
    2019: (
        "we completed the acquisition of the Jardine Lloyd Thompson Group",
        "achieve any expected cost savings or synergies from the integration of JLT",
        "The completed JLT purchase adds scale. The effect on recurring earnings depends on retaining "
        "clients and realizing the expected cost savings."),
    2020: (
        "adverse impact to the Company’s revenue growth, primarily in our businesses that are discretionary in nature",
        "restrictions on travel and other cost containment measures",
        "The pandemic hurt discretionary work most. Travel restrictions helped contain expenses, so "
        "a margin held up by those savings may overstate the resilience of advisory demand."),
    2021: (
        "substantially integrated JLT into all of its business operations",
        "such as insurers, through disintermediation",
        "Management reported substantial integration of JLT into operations. The added scale can help serve large accounts, but "
        "insurers can still reach clients directly."),
    2022: (
        "accelerate clients’ desire to conduct a buyout or third-party risk transfer",
        "a loss in longer term recurring revenue related to the plan",
        "A pension buyout may generate an immediate advisory fee for Mercer while ending a longer "
        "stream of recurring plan revenue."),
    2023: (
        "growth in new business and renewals",
        "an increase in fiduciary income due to higher interest rates",
        "We are actively investing in generative AI tools.",
        "The company credited renewals and new clients for growth, along with higher interest on client funds. That income "
        "can reverse. Internal generative AI tools may save time but also make routine advice easier to replicate."),
    2024: (
        "completed the acquisition of McGriff Insurance Services",
        "successfully integrate or achieve the intended benefits of the acquisition of McGriff",
        "our internal generative AI tool, LenAI",
        "The acquisition of McGriff adds clients and integration risk. Internal use of LenAI may improve "
        "productivity, while competitors could use similar tools to lower fees."),
    2025: (
        "The consulting business faces competition from global, regional and local firms",
        "new entrants utilizing generative AI",
        "our internal generative AI tool, LenAI",
        "The company identifies consulting rivals using generative AI tools. Clients could automate routine analysis "
        "while still needing advice on risk transfer. The firm's own LenAI may lower delivery costs."),
}


def readings(annual_docs):
    out = []
    for fy, doc in sorted(annual_docs.items()):
        *quotes, assessment = READINGS[fy]
        key = "K06" if fy == 2006 else f"K{fy}"
        if fy >= 2023:
            quotes.append("the threat of digital disruption and other technological change such as generative AI")
        for quote in quotes:
            doc.quote(quote)
        out.append(dict(fy=fy, source=key, published=doc.source["published"], quotes=quotes,
                        assessment=assessment))
    assert len(out) == len(READINGS)
    return out
