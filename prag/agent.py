import os
from dotenv import load_dotenv
from langchain_core.tools import Tool
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_react_agent

from tools.database import rechercher_client, rechercher_produit
from tools.finance import obtenir_cours_action, obtenir_cours_crypto
from tools.calculs import calculer_interets_composes, calculer_marge, calculer_mensualite_pret, calculer_tva
from tools.api_publique import convertir_devise
from tools.texte import  extraire_mots_cles, formater_rapport, resumer_texte
from tools.recommandation import recommander_produits

tools =[
    # ── Outil 1 : Base de données ─────────────────────────────────────
    Tool(name='rechercher_client', func=rechercher_client,
         description='Recherche un client par nom ou ID (ex: C001). '
                     'Retourne solde, type de compte, historique achats.'),
    Tool(name='rechercher_produit', func=rechercher_produit,
         description='Recherche un produit par nom ou ID. '
                     'Retourne prix HT, TVA, prix TTC, stock.'),
    # ── Outil 2 : Données financières ─────────────────────────────────
    Tool(name='cours_action', func=obtenir_cours_action,
         description='Cours boursier d\'une action. '
                     'Entrée : symbole majuscule ex AAPL, MSFT, TSLA, LVMH, AIR.'),
    Tool(name='cours_crypto', func=obtenir_cours_crypto,
         description='Cours d\'une crypto. '
                     'Entrée : symbole ex BTC, ETH, SOL, BNB, DOGE.'),
    # ── Outil 3 : Calculs financiers ──────────────────────────────────
    Tool(name='calculer_tva', func=calculer_tva,
         description='Calcule TVA et prix TTC. Entrée : prix_ht,taux ex 100,20.'),
    Tool(name='calculer_interets', func=calculer_interets_composes,
         description='Intérêts composés. Entrée : capital,taux_annuel,années ex 10000,5,3.'),
    Tool(name='calculer_marge', func=calculer_marge,
         description='Marge commerciale. Entrée : prix_vente,cout_achat ex 150,80.'),
    Tool(name='calculer_mensualite', func=calculer_mensualite_pret,
         description='Mensualité prêt. Entrée : capital,taux_annuel,mois ex 200000,3.5,240.'),
    # ── Outil 4 : API publique ────────────────────────────────────────
    Tool(name='convertir_devise', func=convertir_devise,
         description='Conversion de devises en temps réel (API Frankfurter). '
                     'Entrée : montant,DEV_SOURCE,DEV_CIBLE ex 100,USD,EUR.'),
    # ── Outil 5 : Transformation de texte ────────────────────────────
    Tool(name='resumer_texte', func=resumer_texte,
         description='Résume un texte et donne des statistiques. Entrée : texte complet.'),
    Tool(name='formater_rapport', func=formater_rapport,
         description='Formate en rapport. Entrée : Cle1:Val1|Cle2:Val2.'),
    Tool(name='extraire_mots_cles', func=extraire_mots_cles,
         description='Extrait les mots-clés d\'un texte. Entrée : texte complet.'),
    # ── Outil 6 : Recommandation ─────────────────────────────────────
    Tool(name='recommander_produits', func=recommander_produits,
         description='Recommandations produits. '
                     'Entrée : budget,categorie,type_compte ex 300,Informatique,Premium. '
                     'Catégories : Informatique, Mobilier, Audio, Toutes. '
                     'Types : Standard, Premium, VIP.'),
]

PROMPT_TEMPLATE = """Tu es un assistant professionnel pour une PME. Tu aides avec :
- La recherche de clients et produits
- Les cours boursiers et crypto
- Les calculs financiers (TVA, interets, marge, pret)
- La conversion de devises
- Le traitement de texte
- Les recommandations produits

Reponds toujours en francais. Sois precis et concis.

Tu as acces aux outils suivants :

{tools}

Noms des outils : {tool_names}

Utilise le format suivant :

Question: la question de l'utilisateur
Thought: reflechis a ce que tu dois faire
Action: un des [{tool_names}]
Action Input: l'entree de l'outil
Observation: le resultat de l'outil
... (repete Thought/Action/Action Input/Observation si necessaire)
Thought: je connais la reponse finale
Final Answer: la reponse finale

Question: {input}
Thought:{agent_scratchpad}"""

prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)

load_dotenv()


def creer_agent():
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    agent = create_react_agent(llm, tools, prompt)
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=10,
    )


def interroger_agent(agent, question: str) -> str:
    reponse = agent.invoke({"input": question})
    return reponse["output"]
