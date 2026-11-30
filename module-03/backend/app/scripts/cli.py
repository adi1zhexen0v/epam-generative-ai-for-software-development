from app.services.rag import answer

def main() -> None:
    while True:
        question = input("Question (empty to exit): ").strip()
        if not question:
            break
        print(f"\n{answer(question)}\n")

if __name__ == "__main__":
    main()
