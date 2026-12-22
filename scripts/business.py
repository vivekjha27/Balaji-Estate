"""One complete business record, reused in every page's structured data."""
SITE = 'https://balaji-estate.vercel.app/'

BUSINESS = {
    "@type": ["RealEstateAgent", "Organization"],
    "@id": SITE + "#business",
    "name": "Balaji Estate Property Solutions",
    "alternateName": "Balaji Estate",
    "url": SITE,
    "logo": {"@type": "ImageObject", "url": SITE + "logo.png", "width": 324, "height": 248},
    "image": SITE + "og-1.jpg",
    "description": "Real estate advisory in Malad West, Mumbai, helping clients buy, sell and rent homes and offices across the western suburbs since 2000.",
    "telephone": "+91 99875 02755",
    "email": "balajiestateconsultants@gmail.com",
    "priceRange": "₹1.95 Cr to ₹14.50 Cr",
    "foundingDate": "2000",
    "founder": {"@type": "Person", "name": "Harish Khanna"},
    "address": {"@type": "PostalAddress",
                "streetAddress": "Shop No. 4, Shiv Bhakti Apartment, Ahimsa Marg, off New Link Road",
                "addressLocality": "Malad West, Mumbai", "postalCode": "400064",
                "addressRegion": "Maharashtra", "addressCountry": "IN"},
    "openingHours": "Mo-Sa 10:00-20:00",
    "areaServed": ["Malad West", "Goregaon West", "Kandivali West", "Andheri West", "Bangur Nagar", "Juhu", "Bandra West"],
    "contactPoint": {"@type": "ContactPoint", "telephone": "+91 99875 02755", "contactType": "sales",
                     "areaServed": "IN", "availableLanguage": "en"},
    "identifier": {"@type": "PropertyValue", "name": "MahaRERA agent registration", "value": "A51800044944"},
}


def business(context=True):
    b = dict(BUSINESS)
    if context:
        b = {"@context": "https://schema.org", **b}
    return b
