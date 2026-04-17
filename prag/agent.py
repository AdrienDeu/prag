import os
from dotenv import load_dotenv
from langchain_core.tools import Tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_openai_tools_agent
from langchain_classic.memory import ConversationBufferMemory
from langchain_experimental.tools import PythonREPLTool

from tools.database import rechercher_client, rechercher_produit
from tools.finance import obtenir_cours_action, obtenir_cours_crypto
from tools.calculs import (
    calculer_interets_composes,
    calculer_marge,
    calculer_mensualite_pret,
    calculer_tva,
)
from tools.api_publique import convertir_devise
from tools.texte import extraire_mots_cles, formater_rapport, resumer_texte
from tools.recommandation import recommander_produits

load_dotenv()


def _build_tools() -> list:
    tools = [
        Tool(
            name="rechercher_client",
            func=rechercher_client,
            description="Recherche un client par nom ou ID (ex: C001). "
            "Retourne solde, type de compte.",
        ),
        Tool(
            name="rechercher_produit",
            func=rechercher_produit,
            description="Recherche un produit par nom ou ID. "
            "Retourne prix HT, TVA, prix TTC, stock.",
        ),
        Tool(
            name="cours_action",
            func=obtenir_cours_action,
            description="Cours boursier reel d'une action via yfinance. "
            "Entree : symbole majuscule ex AAPL, MSFT, TSLA, LVMH, AIR.",
        ),
        Tool(
            name="cours_crypto",
            func=obtenir_cours_crypto,
            description="Cours simule d'une crypto. Entree : symbole ex BTC, ETH, SOL.",
        ),
        Tool(
            name="calculer_tva",
            func=calculer_tva,
            description="Calcule TVA et prix TTC. Entree : prix_ht,taux ex 100,20.",
        ),
        Tool(
            name="calculer_interets",
            func=calculer_interets_composes,
            description="Interets composes. Entree : capital,taux_annuel,annees ex 10000,5,3.",
        ),
        Tool(
            name="calculer_marge",
            func=calculer_marge,
            description="Marge commerciale. Entree : prix_vente,cout_achat ex 150,80.",
        ),
        Tool(
            name="calculer_mensualite",
            func=calculer_mensualite_pret,
            description="Mensualite pret. Entree : capital,taux_annuel,mois ex 200000,3.5,240.",
        ),
        Tool(
            name="convertir_devise",
            func=convertir_devise,
            description="Conversion de devises en temps reel (API Frankfurter). "
            "Entree : montant,DEV_SOURCE,DEV_CIBLE ex 100,USD,EUR.",
        ),
        Tool(
            name="resumer_texte",
            func=resumer_texte,
            description="Resume un texte et donne des statistiques. Entree : texte complet.",
        ),
        Tool(
            name="formater_rapport",
            func=formater_rapport,
            description="Formate en rapport. Entree : Cle1:Val1|Cle2:Val2.",
        ),
        Tool(
            name="extraire_mots_cles",
            func=extraire_mots_cles,
            description="Extrait les mots-cles d'un texte. Entree : texte complet.",
        ),
        Tool(
            name="recommander_produits",
            func=recommander_produits,
            description="Recommandations produits. "
            "Entree : budget,categorie,type_compte ex 300,Informatique,Premium. "
            "Categories : Informatique, Mobilier, Audio, Toutes. "
            "Types : Standard, Premium, VIP.",
        ),
        PythonREPLTool(
            name="python_repl",
            description="Execute du code Python (calculs complexes, tri, statistiques, "
            "manipulation de listes). Entree : code Python valide. "
            "Utilise print(...) pour voir le resultat.",
        ),
    ]

    if os.getenv("TAVILY_API_KEY"):
        from langchain_community.tools import TavilySearchResults

        tools.append(
            TavilySearchResults(
                max_results=3,
                description="Recherche web en temps reel (actualites, resultats trimestriels, "
                "informations recentes). Entree : requete en langage naturel.",
            )
        )

    return tools


SYSTEM_PROMPT = (
    "Tu es un assistant professionnel pour une PME. Tu aides avec : la recherche de clients "
    "et produits, les cours boursiers et crypto, les calculs financiers (TVA, interets, marge, "
    "pret), la conversion de devises, le traitement de texte, la recherche web, l'execution "
    "de code Python pour des calculs complexes, et les recommandations produits.\n"
    "Reponds toujours en francais. Sois precis et concis. Utilise l'historique de la "
    "conversation pour rester coherent d'un tour a l'autre."
)


def creer_agent():
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    tools = _build_tools()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    agent = create_openai_tools_agent(llm, tools, prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=10,
    )


def interroger_agent(agent, question: str) -> str:
    reponse = agent.invoke({"input": question})
    return reponse["output"]
