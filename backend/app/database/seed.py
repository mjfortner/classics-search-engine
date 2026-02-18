"""
Seed script for populating the database with classical texts.
Includes passages from:
- Homer's Iliad
- Apollonius' Argonautica
- Marcus Aurelius' Meditations
"""

import asyncio
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv()

from app.database.db import init_db, insert_passage, clear_database, get_passage_count
from app.services.query_parser import get_embedding

# Sample passages from Homer's Iliad
ILIAD_PASSAGES = [
    {
        "book": "1",
        "section": "1-7",
        "original_text": """μῆνιν ἄειδε θεὰ Πηληϊάδεω Ἀχιλῆος
οὐλομένην, ἣ μυρί᾽ Ἀχαιοῖς ἄλγε᾽ ἔθηκε,
πολλὰς δ᾽ ἰφθίμους ψυχὰς Ἄϊδι προΐαψεν
ἡρώων, αὐτοὺς δὲ ἑλώρια τεῦχε κύνεσσιν
οἰωνοῖσί τε πᾶσι, Διὸς δ᾽ ἐτελείετο βουλή,
ἐξ οὗ δὴ τὰ πρῶτα διαστήτην ἐρίσαντε
Ἀτρεΐδης τε ἄναξ ἀνδρῶν καὶ δῖος Ἀχιλλεύς.""",
        "translation": """Sing, O goddess, the anger of Achilles son of Peleus,
that brought countless ills upon the Achaeans.
Many a brave soul did it send hurrying down to Hades,
and many a hero did it yield a prey to dogs
and vultures, for so were the counsels of Zeus fulfilled
from the day on which the son of Atreus, king of men,
and great Achilles, first fell out with one another.""",
        "themes": ["anger", "fate", "heroism", "divine will"],
        "characters": ["Achilles", "Agamemnon", "Zeus"]
    },
    {
        "book": "6",
        "section": "440-465",
        "original_text": """Ἕκτορ ἀτὰρ σύ μοί ἐσσι πατὴρ καὶ πότνια μήτηρ
ἠδὲ κασίγνητος, σὺ δέ μοι θαλερὸς παρακοίτης·
ἀλλ᾽ ἄγε νῦν ἐλέαιρε καὶ αὐτοῦ μίμν᾽ ἐπὶ πύργῳ,
μὴ παῖδ᾽ ὀρφανικὸν θήῃς χήρην τε γυναῖκα.""",
        "translation": """Hector, you are father to me, and my honored mother,
you are my brother, and you are my strong husband.
Come now, have pity and stay here upon the tower,
do not make your child an orphan, your wife a widow.""",
        "themes": ["love", "family", "war", "farewell"],
        "characters": ["Hector", "Andromache"]
    },
    {
        "book": "22",
        "section": "131-144",
        "original_text": """ὣς ἄρα φωνήσας εἴρυσε φάσγανον ὀξύ,
τό οἱ ὑπὸ λαπάρην τέτατο μέγα τε στιβαρόν τε,
οἴμησεν δὲ ἀλείς, ὥς τ᾽ αἰετὸς ὑψιπετήεις,
ὅς τ᾽ εἶσιν πεδίονδε διὰ νεφέων ἐρεβεννῶν
ἁρπάξων ἢ ἄρν᾽ ἀμαλὴν ἢ πτῶκα λαγωόν·
ὣς Ἕκτωρ οἴμησε τινάσσων φάσγανον ὀξύ.""",
        "translation": """So speaking he drew his sharp sword,
that hung great and strong beneath his flank,
and gathered himself and swooped like a high-flying eagle
that darts to the plain through dark clouds
to seize a tender lamb or a cowering hare;
so Hector swooped, brandishing his sharp sword.""",
        "themes": ["combat", "heroism", "fate", "death"],
        "characters": ["Hector", "Achilles"]
    },
    {
        "book": "22",
        "section": "359-366",
        "original_text": """τὸν δ᾽ ὀλιγοδρανέων προσέφη κορυθαίολος Ἕκτωρ·
λίσσομ᾽ ὑπὲρ ψυχῆς καὶ γούνων σῶν τε τοκήων,
μή με ἔα παρὰ νηυσὶ κύνας καταδάψαι Ἀχαιῶν,
ἀλλὰ σὺ μὲν χαλκόν τε ἅλις χρυσόν τε δέδεξο,
δῶρα τά τοι δώσουσι πατὴρ καὶ πότνια μήτηρ,
σῶμα δὲ οἴκαδ᾽ ἐμὸν δόμεναι πάλιν, ὄφρα πυρός με
Τρῶες καὶ Τρώων ἄλοχοι λελάχωσι θανόντα.""",
        "translation": """Then, with little strength left, Hector of the flashing helm said to him:
I beg you by your life and knees and parents,
do not let the dogs devour me by the ships of the Achaeans,
but accept the bronze and gold in abundance,
the gifts my father and lady mother will give you,
and give my body back home, so that the Trojans
and the wives of Trojans may give me my due portion of fire in death.""",
        "themes": ["death", "honor", "supplication", "burial"],
        "characters": ["Hector", "Achilles"]
    },
    {
        "book": "5",
        "section": "1-8",
        "original_text": """ἔνθ᾽ αὖ Τυδεΐδῃ Διομήδεϊ Παλλὰς Ἀθήνη
δῶκε μένος καὶ θάρσος, ἵν᾽ ἔκδηλος μετὰ πᾶσιν
Ἀργείοισι γένοιτο ἰδὲ κλέος ἐσθλὸν ἄροιτο·
δαῖέ οἱ ἐκ κόρυθός τε καὶ ἀσπίδος ἀκάματον πῦρ,
ἀστέρ᾽ ὀπωρινῷ ἐναλίγκιον, ὅς τε μάλιστα
λαμπρὸν παμφαίνῃσι λελουμένος ὠκεανοῖο·
τοῖόν οἱ πῦρ δαῖεν ἀπὸ κρατός τε καὶ ὤμων.""",
        "translation": """Then Pallas Athena gave Tydeus' son Diomedes
strength and courage, that he might be conspicuous among all
the Argives and win glorious renown.
She kindled from his helm and shield unwearying fire,
like the star of harvest-time that shines most brightly
when bathed in the waters of Ocean;
such was the fire she kindled from his head and shoulders.""",
        "themes": ["divine favor", "heroism", "combat", "glory"],
        "characters": ["Diomedes", "Athena"]
    },
    {
        "book": "5",
        "section": "330-342",
        "original_text": """ἔνθά κεν αὖτε Τρῶες ἀρηϊφίλων ὑπ᾽ Ἀχαιῶν
Ἴλιον εἰσανέβησαν ἀναλκείῃσι δαμέντες,
εἰ μὴ ἄρ᾽ ὀξὺ νόησε βοὴν ἀγαθὸς Διομήδης.
ἧκε δ᾽ ἐπ᾽ Αἰνείᾳ χαλκήρεϊ δουρὶ φαεινῷ.""",
        "translation": """Then once more would the Trojans have climbed into Ilios,
overcome by the cowardice of the war-loving Achaeans,
had not Diomedes of the loud war-cry quickly perceived it.
He hurled at Aeneas with his bronze-tipped bright spear.""",
        "themes": ["combat", "heroism", "divine intervention"],
        "characters": ["Diomedes", "Aeneas"]
    },
    {
        "book": "24",
        "section": "486-506",
        "original_text": """αὐτὰρ Ἀχιλλεὺς κλαῖε φίλον πατέρ᾽, ἄλλοτε δ᾽ αὖτε
Πάτροκλον· τῶν δὲ στοναχὴ κατὰ δώματ᾽ ὀρώρει.
αὐτὰρ ἐπεί ῥα γόοιο τετάρπετο δῖος Ἀχιλλεύς,
καί οἱ ἀπὸ πραπίδων ἦλθ᾽ ἵμερος ἠδ᾽ ἀπὸ γυίων,
αὐτίκ᾽ ἀπὸ θρόνου ὦρτο, γέροντα δὲ χειρὸς ἀνίστη
οἰκτίρων πολιόν τε κάρη πολιόν τε γένειον.""",
        "translation": """But Achilles wept for his own father, and now again
for Patroclus; and the sound of their lamentation rose throughout the house.
But when noble Achilles had had his fill of weeping,
and the longing for it had gone from his heart and limbs,
immediately he rose from his seat, and raised the old man by the hand,
pitying his grey head and grey beard.""",
        "themes": ["grief", "compassion", "reconciliation", "mortality"],
        "characters": ["Achilles", "Priam", "Patroclus"]
    }
]

# Sample passages from Apollonius' Argonautica
ARGONAUTICA_PASSAGES = [
    {
        "book": "1",
        "section": "1-4",
        "original_text": """Ἀρχόμενος σέο Φοῖβε παλαιγενέων κλέα φωτῶν
μνήσομαι οἳ Πόντοιο κατὰ στόμα καὶ διὰ πέτρας
Κυανέας βασιλῆος ἐφημοσύνῃ Πελίαο
χρύσειον μετὰ κῶας ἐύζυγον ἤλασαν Ἀργώ.""",
        "translation": """Beginning with you, O Phoebus, I will recount the famous deeds of men of old,
who through the mouth of Pontus and through the Clashing Rocks,
at the command of King Pelias,
drove the well-benched Argo in quest of the golden fleece.""",
        "themes": ["quest", "heroism", "divine invocation", "adventure"],
        "characters": ["Apollo", "Pelias", "Jason"]
    },
    {
        "book": "1",
        "section": "1207-1239",
        "original_text": """ἔνθα δ᾽ ἐὺς Ἡρακλῆα λιπὼν ἀέκοντα νέεσθαι
Πολυφήμῳ ἅμ᾽ ἤιε· τοὶ δ᾽ ἐλελίμμενοι αὐτῶς
μαστεύεσκον Ὕλαν, ἑτέρωσε δὲ νῆα κίχανον.""",
        "translation": """There noble Heracles was left behind unwillingly,
along with Polyphemus; and they, left behind just so,
kept searching for Hylas, while the ship went on its way elsewhere.""",
        "themes": ["abandonment", "loss", "friendship", "quest"],
        "characters": ["Heracles", "Hylas", "Polyphemus"]
    },
    {
        "book": "1",
        "section": "1261-1272",
        "original_text": """Ἡρακλέης δ᾽ ἥρωας ἀμείλικτον μενεαίνων
νεῖκος ἐπεσσεύοντο· περὶ φρεσὶ δ᾽ ἄσχετος ὁρμὴ
ἔπλετ᾽ ἀποπλείειν Μυσῶν χθόνα. τοῖο δ᾽ ἕκητι
νόσφιν ἑῆς ἀλόχοιο καὶ ἀγλαοῦ Ὕλαο
κάλλιπον Ἡρακλῆα μεταλλήξαντα κελεύθου.""",
        "translation": """Heracles, fiercely angry at the heroes,
rushed upon them with reproach; for in his heart an irresistible urge
arose to sail away from the land of the Mysians. But for his sake,
apart from his dear wife and noble Hylas,
they left Heracles behind, abandoning his path.""",
        "themes": ["anger", "abandonment", "heroism", "loss"],
        "characters": ["Heracles", "Hylas"]
    },
    {
        "book": "2",
        "section": "178-193",
        "original_text": """αἶψα δ᾽ ἀρ᾽ Αἰσονίδης μὲν ἀπ᾽ αἰθαλόεντος ἀρούρης
θερμὰ βοῶν ὑπέδεκτο παλαισμοσύνῃ δαμασθέντων
σπέρματα, δεινὸν δ᾽ αὖθι παρ᾽ ἠπείροιο κάρηνα
νάσσατο θωρηκτὰς ἐπὶ δούρασι τεῖχος ἄρηος.""",
        "translation": """Quickly then the son of Aeson received from the smoking field
the hot seeds of the bulls subdued by his wrestling,
and terribly there by the headland
he settled the armed warriors upon spears, a wall of war.""",
        "themes": ["trial", "heroism", "magic", "conquest"],
        "characters": ["Jason"]
    },
    {
        "book": "3",
        "section": "275-298",
        "original_text": """αὐτὰρ ὅ γ᾽ Αἰήταο θυγατρὶ μετέσσυτο Μήδειαν·
τὴν δὲ χλόος εἷλε παρήϊα, κὰδ δέ οἱ ἦτορ
θυμὸς ἄκων λύθη, χλωρὴ δ᾽ ἀνέτελλε παρειή.
κουριδίῳ ἐνὶ λέκτρῳ ἀκήδεστον κατέδαρθον.""",
        "translation": """But he rushed after Medea, daughter of Aeetes;
and pallor seized her cheeks, and her heart
unwillingly melted within her, and her cheek grew pale.
In her maiden bed she slept without care.""",
        "themes": ["love", "enchantment", "fate"],
        "characters": ["Jason", "Medea", "Aeetes"]
    },
    {
        "book": "4",
        "section": "1635-1650",
        "original_text": """ἔνθα μὲν Αἰήτεω παῖδα κλυτὸν Αἰσονίδης
ἠγάγετ᾽ ἐς θάλαμον· τοὶ δ᾽ ἀμφίεπον μέγα κῶας
χρύσεον, ἀστράπτον δ᾽ ὅσον αἰγλήεντος ἀνακτός.""",
        "translation": """There the son of Aeson led the famous daughter of Aeetes
to the bridal chamber; and they tended the great fleece,
golden, flashing as much as a gleaming lord.""",
        "themes": ["marriage", "triumph", "golden fleece"],
        "characters": ["Jason", "Medea"]
    }
]

# Sample passages from Marcus Aurelius' Meditations
MEDITATIONS_PASSAGES = [
    {
        "book": "2",
        "section": "1",
        "original_text": """Ἕωθεν προλέγειν ἑαυτῷ· συντεύξομαι περιέργῳ, ἀχαρίστῳ, ὑβριστῇ, δολερῷ, βασκάνῳ, ἀκοινωνήτῳ· πάντα ταῦτα συμβέβηκεν ἐκείνοις παρὰ τὴν ἄγνοιαν τῶν ἀγαθῶν καὶ κακῶν.""",
        "translation": """Begin the morning by saying to yourself: I shall meet with the busybody, the ungrateful, arrogant, deceitful, envious, unsocial. All these things happen to them by reason of their ignorance of what is good and evil.""",
        "themes": ["stoicism", "equanimity", "human nature", "preparation"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "2",
        "section": "14",
        "original_text": """Κἂν τρισχίλια ἔτη βιώσεσθαι μέλλῃς καὶ τοσαυτάκις μύρια, ὅμως μέμνησο ὅτι οὐδεὶς ἄλλον ἀποβάλλει βίον ἢ τοῦτον ὃν ζῇ, οὐδὲ ἄλλον ζῇ ἢ ὃν ἀποβάλλει.""",
        "translation": """Even if you were to live three thousand years, or even thirty thousand, remember that no one loses any other life than the one he is living, nor does he live any other than the one he loses.""",
        "themes": ["mortality", "present moment", "stoicism", "time"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "4",
        "section": "3",
        "original_text": """Οἱ ἄνθρωποι ἀναχωρήσεις αὑτοῖς ζητοῦσιν ἀγροικίας καὶ αἰγιαλοὺς καὶ ὄρη, καὶ σὺ μάλιστα φιλεῖς τὰ τοιαῦτα ποθεῖν. ὅλον δὲ τοῦτο ἰδιωτικώτατόν ἐστιν, ἐξὸν ἧς ἂν ὥρας ἐθελήσῃς εἰς ἑαυτὸν ἀναχωρεῖν.""",
        "translation": """Men seek retreats for themselves, houses in the country, seashores, and mountains; and you too are wont to desire such things very much. But this is altogether a mark of the most common sort of men, for it is in your power whenever you choose to retire into yourself.""",
        "themes": ["inner peace", "stoicism", "self-sufficiency", "retreat"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "4",
        "section": "49",
        "original_text": """Ὡς ὁ Ἑλλήσποντος διαπλέων ἔλεγε· σπεῦδε, οὐ μένει ἡ θάλασσα. οὕτω καὶ ἡμεῖς· σπεῦδε, οὐ μένει ὁ βίος.""",
        "translation": """As one who was sailing across the Hellespont said: Hasten, the sea does not wait. So too with us: Hasten, life does not wait.""",
        "themes": ["urgency", "mortality", "action", "time"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "5",
        "section": "16",
        "original_text": """Οἷα ἂν πολλάκις φαντασθῇς, τοιαύτη σοι ἔσται ἡ διάνοια· βάπτεται γὰρ ὑπὸ τῶν φαντασιῶν ἡ ψυχή.""",
        "translation": """Such as are your habitual thoughts, such also will be the character of your mind; for the soul is dyed by the thoughts.""",
        "themes": ["mind", "thoughts", "character", "stoicism"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "6",
        "section": "15",
        "original_text": """Μὴ μόνον συμπνεῖν τῷ περιέχοντι ἀέρι, ἀλλὰ ἤδη καὶ συμφρονεῖν τῷ περιέχοντι πάντα νοερῷ.""",
        "translation": """No longer merely to breathe with the air that surrounds you, but now also to think with the intelligence that surrounds all things.""",
        "themes": ["universal reason", "connection", "stoicism", "cosmos"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "7",
        "section": "9",
        "original_text": """Τὰ πράγματα οὐχ ἅπτεται τῆς ψυχῆς, ἀλλ᾽ ἔξω ἕστηκεν ἀτρεμοῦντα· αἱ δὲ ὀχλήσεις ἐκ μόνης τῆς ἔνδον ὑπολήψεως.""",
        "translation": """Things do not touch the soul, for they are external and remain unmoved; but our perturbations come only from the opinion which is within.""",
        "themes": ["perception", "inner peace", "stoicism", "externals"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "8",
        "section": "47",
        "original_text": """Εἰ μὲν διὰ τὰ ἔξω λυπῇ, οὐκ ἐκεῖνό σε ἐνοχλεῖ, ἀλλὰ τὸ σὸν περὶ αὐτοῦ κρῖμα.""",
        "translation": """If you are distressed by anything external, the pain is not due to the thing itself, but to your estimate of it; and this you have the power to revoke at any moment.""",
        "themes": ["perception", "control", "stoicism", "adversity"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "9",
        "section": "3",
        "original_text": """Τῆς μὲν φύσεως ὡς ἀσθενὴς ἀπελθεῖν μὴ περιμείνῃς, ἀλλὰ ὡς ἰσχυρὸς αὐτὸς ἀπόστηθι.""",
        "translation": """Do not wait for nature to send you away as a weakling, but depart yourself like a strong man.""",
        "themes": ["death", "courage", "stoicism", "agency"],
        "characters": ["Marcus Aurelius"]
    },
    {
        "book": "10",
        "section": "16",
        "original_text": """Μηκέτι πλανῶ· οὔτε γὰρ τὰ ὑπομνηματίδιά σου ἀναγνώσεσθαι μέλλεις οὔτε τὰς τῶν παλαιῶν Ῥωμαίων καὶ Ἑλλήνων πράξεις.""",
        "translation": """No longer wander at hazard; for you will not read your own memoirs, nor the deeds of the ancient Romans and Hellenes.""",
        "themes": ["focus", "mortality", "action", "present"],
        "characters": ["Marcus Aurelius"]
    }
]


async def generate_embeddings_for_passage(passage: dict) -> list[float]:
    """Generate embedding for a passage combining original and translation."""
    text = f"{passage['translation']} {' '.join(passage['themes'])} {' '.join(passage.get('characters', []))}"
    return await get_embedding(text)


async def seed_database():
    """Seed the database with sample passages."""
    print("Initializing database...")
    init_db()

    # Check if already seeded
    count = get_passage_count()
    if count > 0:
        print(f"Database already contains {count} passages. Skipping seed.")
        return

    print("Seeding database with classical texts...")

    # Seed Iliad passages
    print("\nAdding Homer's Iliad passages...")
    for passage in ILIAD_PASSAGES:
        print(f"  - Iliad {passage['book']}.{passage['section']}")
        embedding = await generate_embeddings_for_passage(passage)
        insert_passage(
            author="Homer",
            work="Iliad",
            book=passage["book"],
            section=passage["section"],
            original_text=passage["original_text"],
            translation=passage["translation"],
            language="greek",
            themes=passage["themes"],
            characters=passage.get("characters", []),
            embedding=embedding
        )

    # Seed Argonautica passages
    print("\nAdding Apollonius' Argonautica passages...")
    for passage in ARGONAUTICA_PASSAGES:
        print(f"  - Argonautica {passage['book']}.{passage['section']}")
        embedding = await generate_embeddings_for_passage(passage)
        insert_passage(
            author="Apollonius Rhodius",
            work="Argonautica",
            book=passage["book"],
            section=passage["section"],
            original_text=passage["original_text"],
            translation=passage["translation"],
            language="greek",
            themes=passage["themes"],
            characters=passage.get("characters", []),
            embedding=embedding
        )

    # Seed Meditations passages
    print("\nAdding Marcus Aurelius' Meditations passages...")
    for passage in MEDITATIONS_PASSAGES:
        print(f"  - Meditations {passage['book']}.{passage['section']}")
        embedding = await generate_embeddings_for_passage(passage)
        insert_passage(
            author="Marcus Aurelius",
            work="Meditations",
            book=passage["book"],
            section=passage["section"],
            original_text=passage["original_text"],
            translation=passage["translation"],
            language="greek",
            themes=passage["themes"],
            characters=passage.get("characters", []),
            embedding=embedding
        )

    final_count = get_passage_count()
    print(f"\nSeeding complete! Database now contains {final_count} passages.")


if __name__ == "__main__":
    asyncio.run(seed_database())
