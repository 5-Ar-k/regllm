# Legal position by jurisdiction

regllm reads regulation from public sources and turns it into training and
evaluation data. Whether that data may contain the regulation's own words
depends on each source's copyright rules and terms of use. This page sets out
the position regllm takes for every source it supports, and how the tool
behaves as a result.

**This is our reading of the published terms, checked in December 2026. It is
not legal advice.** Terms change. If your firm will redistribute a dataset,
have your own counsel confirm the position for the sources you use.

## The three positions

| Position | What it means | What regllm does |
|---|---|---|
| **Ships text** | The law or the source's terms allow reuse, usually with attribution. | Fetches the text, keeps short verbatim quotes in records, and writes the attribution into every provision. |
| **Fetch for the user** | You may read and use the text, but the terms don't allow us to redistribute it. | Fetches on your request for your own use. Datasets built from it are for use inside your firm; regllm warns you before you share them. |
| **Your files only** | The terms ban automated access, or the site blocks honest automated clients. | Never connects to the site. Reads copies you have obtained yourself and marks every record so it isn't redistributed by mistake. |

regllm never disguises itself as a web browser, never works around a bot
challenge, and follows each source's published rate limits and access windows.

## Summary

| Jurisdiction | Source | Position | Basis |
|---|---|---|---|
| United States | eCFR (incl. SEC rules in 17 CFR) | Ships text | US Government works are not subject to copyright (17 U.S.C. §105). |
| United States | sec.gov | Ships text | SEC states site information may be copied without permission. Fetching requires your own contact User-Agent and at most 10 requests a second. |
| European Union | EUR-Lex (CELLAR) | Ships text | Commission Decision 2011/833/EU; consolidated texts under CC BY 4.0. Only the Official Journal is authentic. |
| United Kingdom | legislation.gov.uk | Ships text | Open Government Licence v3.0. |
| United Kingdom | FCA Handbook | Your files only | The FCA cites the Open Government Licence, but the Handbook site's own terms ban bots and republication, and there is no public API. Unresolved until the FCA confirms in writing. |
| Singapore | Singapore Statutes Online | Ships text, with conditions | The Attorney-General's Chambers permits reuse of legislation with acknowledgement; automated extraction only 03:00 to 07:00 Singapore time. |
| Singapore | MAS notices and guidelines | Your files only | MAS terms forbid reproduction or redistribution without written permission. |
| India | India Code | Fetch for the user | The portal's policy prohibits copying and systematic extraction without permission. Gazetted rules and regulations may be reproduced (Copyright Act 1957, s.52(1)(q)(i)). |
| India | SEBI | Your files only | Reproduction requires permission by email. |
| India | RBI | Your files only | RBI allows exact, unmodified quotes with credit, but its site blocks honest automated clients, so regllm reads your copies. Quotes must stay unmodified. |
| India | IFSCA | Your files only | All rights reserved; no reuse policy published. |
| Brazil | Planalto, CVM, Banco Central do Brasil | Ships text | Laws, decrees, regulations and other official acts are not protected (Lei 9.610/1998, art. 8, IV). |
| Japan | e-Gov law search | Ships text | Laws and regulations are not protected (Copyright Act art. 13); portal content under the Public Data License 1.0, compatible with CC BY 4.0. |
| Japan | FSA | Ships text | Notices and guidelines are not protected (art. 13); site terms based on the Public Data License 1.0. |
| Japan | Japanese Law Translation | Your files only, labelled unofficial | Public Data License 1.0, but the translations are not official texts and the site needs an interactive session. |
| United Arab Emirates | Federal laws (uaelegislation.gov.ae) | Your files only; the law's own text may ship | Official texts, including translations, are not protected (Federal Decree-Law No. 38 of 2021, Art. 3(2)). The portal blocks automated clients, so regllm reads your copies. You may mark quotes of the law itself as `ships`; leave out the portal's headings and notes. The Arabic text prevails. |
| United Arab Emirates | Central Bank of the UAE Rulebook | Your files only | The site refuses automated access, and its documents forbid reproduction without written permission. The Official Gazette text prevails. |
| United Arab Emirates | Capital Market Authority (formerly SCA) | Fetch for the user | Its terms prohibit unauthorised reproduction. The language a document was first issued in is the official one. |
| United Arab Emirates | VARA rulebooks | Fetch for the user | Copies allowed for personal, non-commercial use. |
| United Arab Emirates | DFSA Rulebook (DIFC) | Your files only | robots.txt bars all crawlers except search engines, and the terms forbid storing the text in any retrieval system without permission. Firms may share short extracts when advising, marked © Dubai Financial Services Authority. |
| United Arab Emirates | DIFC laws | Your files only | The site's terms forbid storing any of its content electronically, and it runs a bot check. |
| United Arab Emirates | ADGM and FSRA Rulebook | Your files only | The terms expressly ban text mining, scraping and automated querying. |
| Saudi Arabia | Bureau of Experts (laws.boe.gov.sa) | Your files only; the law's own text may ship | Laws, official documents and their official translations are not protected (Copyright Law, Royal Decree M/41, Art. 4). We could not reach the site reliably and found no terms of use, so regllm reads your copies. The Arabic text governs. |
| Saudi Arabia | SAMA Rulebook | Your files only | robots.txt bars all crawlers. The terms allow personal use only, and say the rulebook has no legal effect and some translations are under review. |
| Saudi Arabia | Capital Market Authority | Fetch for the user | The terms allow copies for personal use or use within your company, keeping © The Capital Market Authority. English texts are translations of the official Arabic. |

## The UAE and Saudi Arabia

Both countries' copyright laws exclude official legal texts, so the words of a
law can be used freely. The regulators' portals are a separate matter: almost
all of them restrict reuse in their terms, and most block automated access.
regllm therefore reads files you download yourself for nearly every Gulf
source, and never works around a block or a robots.txt rule. For federal UAE
laws and Saudi laws, quotes of the law itself may be shared; the portals'
headings, numbering and annotations should not be. In both countries the
Arabic text is authoritative and English versions are translations, so keep
the Arabic source alongside any English training data where you can.

Before any regllm dataset can include text from the DFSA, SAMA or Central
Bank of the UAE rulebooks, that regulator must give written permission. We
have not asked.

## Attribution strings

regllm writes these into each provision's `source_licence` field, and every
exporter carries them into the training files' metadata.

- **eCFR:** Source: Electronic Code of Federal Regulations (eCFR), ecfr.gov, current as of <date>. US Government work, public domain; not the official legal edition.
- **EUR-Lex:** © European Union, https://eur-lex.europa.eu. Re-used under Commission Decision 2011/833/EU; excerpted and reformatted by regllm. Only the Official Journal is authentic.
- **legislation.gov.uk:** Contains public sector information licensed under the Open Government Licence v3.0.
- **Singapore Statutes Online:** © Government of Singapore, reproduced with the permission of the Attorney-General's Chambers. Unofficial text from Singapore Statutes Online; check https://sso.agc.gov.sg for the latest version.
- **Brazil:** Fonte: <Planalto – Presidência da República | CVM | Banco Central do Brasil>, <URL>. Texto não substitui o publicado no DOU.
- **e-Gov (Japan):** 出典：e-Gov法令検索（デジタル庁）、公共データ利用規約（第1.0版）、regllmが加工
- **FSA (Japan):** 出典：金融庁ウェブサイト（URL）を加工して作成
- **RBI (your files):** Source: Reserve Bank of India, <URL>. Reproduced without modification.
- **UAE federal laws:** Federal Decree-Law No. <n> of <year>, unofficial English translation via uaelegislation.gov.ae; the Arabic text prevails.
- **UAE Capital Market Authority:** Source: UAE Capital Market Authority (uaecma.gov.ae). The official version is the signed original.
- **VARA:** Source: Dubai Virtual Assets Regulatory Authority (VARA) Rulebooks.
- **DFSA:** © Dubai Financial Services Authority.
- **Saudi laws:** Bureau of Experts at the Council of Ministers, unofficial translation; the governing text is the Arabic text.
- **SAMA:** Source: Saudi Central Bank (SAMA), www.sama.gov.sa, with a link to the page.
- **Saudi Capital Market Authority:** © The Capital Market Authority.

## What this means for your firm

- Data built only from **Ships text** sources can be shared, published or
  handed to a vendor for training, with the attribution kept.
- Data built from **Fetch for the user** or **Your files only** sources is for
  training inside your firm. regllm records the position on every provision,
  so `regllm stats` shows you which records can leave the building.
- Model weights trained on any of these sources are a separate question from
  redistributing the text. Ask your counsel.
