"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml

SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()


def pull_prompts_from_langsmith():
    """
    Faz pull do prompt de baixa qualidade do LangSmith Hub e salva localmente.

    Returns:
        True se sucesso, False caso contrário
    """
    prompt_name = "leonanluppi/bug_to_user_story_v1"
    output_path = "prompts/bug_to_user_story_v1.yml"

    print(f"Puxando prompt do LangSmith Hub: {prompt_name}...")

    try:
        prompt = hub.pull(prompt_name)
    except Exception as e:
        print(f"❌ Erro ao puxar prompt '{prompt_name}': {e}")
        return False

    messages = prompt.messages

    system_prompt = ""
    user_prompt = ""

    for message in messages:
        template_text = message.prompt.template if hasattr(message, "prompt") else ""
        role = message.__class__.__name__.lower()

        if "system" in role:
            system_prompt = template_text
        elif "human" in role:
            user_prompt = template_text

    prompt_data = {
        "bug_to_user_story_v1": {
            "description": "Prompt para converter relatos de bugs em User Stories",
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "version": "v1",
            "tags": ["bug-analysis", "user-story", "product-management"],
        }
    }

    if not save_yaml(prompt_data, output_path):
        return False

    print(f"✓ Prompt salvo em: {output_path}")
    return True


def main():
    """Função principal"""
    print_section_header("PULL DE PROMPTS DO LANGSMITH HUB")

    required_vars = ["LANGSMITH_API_KEY"]
    if not check_env_vars(required_vars):
        return 1

    if not pull_prompts_from_langsmith():
        print("\n❌ Falha ao puxar prompt do LangSmith Hub")
        return 1

    print("\n✅ Pull concluído com sucesso!")
    print("\nPróximo passo:")
    print("  Edite prompts/bug_to_user_story_v1.yml para entender o ponto de partida")
    print("  Crie prompts/bug_to_user_story_v2.yml com sua versão otimizada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
