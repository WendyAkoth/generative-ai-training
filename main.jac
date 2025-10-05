import from byllm { Model }

glob llm = Model(model_name="gemini/gemini-2.5-flash", api_key="");

node FunFactRequest {
    has idea: str;
    can generate_fun_fact with FunFactWalker entry {
        visitor.data["idea"] = self.idea;
    }
}

walker FunFactWalker {
    has data: dict = {};
    can start with `root entry {
        visit [-->(`?FunFactRequest)];
    }

    """Generate a fun fact about the following idea: {idea}

    The idea should be unique, engaging, and easy to understand."""
    def get_idea(data: dict) -> str by llm();
}

with entry {
    print("FUN FACTS GENERATOR");
    print("=" * 40);

    topic = input("Enter an idea for your fun fact: ");

    root ++> FunFactRequest(idea=topic);

    print("\nGenerating your idea...");
    agent = FunFactWalker() spawn root;

    idea = agent.get_idea(agent.data);

    print("\n" + "=" * 40);
    print(" Your Fun Fact:");
    print("=" * 40);
    print(idea);
    print("\nStay Brilliant!");
}
