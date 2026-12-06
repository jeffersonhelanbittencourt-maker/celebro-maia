from orquestrador_sessao import SessaoMAIA


def main():
    s = SessaoMAIA()
    print("=== RESPOSTA INICIAL ===")
    print(s.responder("fe e preparo nos ultimos dias"))
    print("\n=== COMANDO AUMENTA ===")
    print(s.responder("aumenta"))
    print("\n=== COMANDO DIMINUI ===")
    print(s.responder("diminui"))


if __name__ == "__main__":
    main()
