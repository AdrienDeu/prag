from agent import creer_agent, interroger_agent

if __name__ == "__main__":
    agent = creer_agent()
    print("Agent pret. Tapez 'quit' pour quitter.\n")
    while True:
        question = input("Vous : ").strip()
        if question.lower() in ("quit", "exit", "q"):
            print("Au revoir !")
            break
        if not question:
            continue
        reponse = interroger_agent(agent, question)
        print(f"\nAssistant : {reponse}\n")
