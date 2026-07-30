"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v2.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub
4. Adiciona metadados (tags, descrição, técnicas utilizadas)

SIMPLIFICADO: Código mais limpo e direto ao ponto.
"""

import os
import sys
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import ChatPromptTemplate
from utils import load_yaml, check_env_vars, print_section_header, validate_prompt_structure

load_dotenv()


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """
    Faz push do prompt otimizado para o LangSmith Hub (PÚBLICO).

    Args:
        prompt_name: Nome do prompt
        prompt_data: Dados do prompt

    Returns:
        True se sucesso, False caso contrário
    """
    try:
        system_prompt = prompt_data["system_prompt"]
        user_prompt = prompt_data.get("user_prompt", "{bug_report}")

        prompt_template = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", user_prompt),
        ])

        description = prompt_data.get("description", "")
        tags = prompt_data.get("tags", [])
        techniques = prompt_data.get("techniques_applied", [])

        full_description = description
        if techniques:
            full_description += f"\n\nTécnicas aplicadas: {', '.join(techniques)}"

        hub.push(
            prompt_name,
            prompt_template,
            new_repo_is_public=True,
            new_repo_description=full_description,
            tags=tags,
        )

        print(f"✓ Push concluído: {prompt_name}")
        print(f"  https://smith.langchain.com/prompts")
        return True

    except Exception as e:
        print(f"❌ Erro ao fazer push do prompt '{prompt_name}': {e}")
        return False


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """
    Valida estrutura básica de um prompt (versão simplificada).

    Args:
        prompt_data: Dados do prompt

    Returns:
        (is_valid, errors) - Tupla com status e lista de erros
    """
    return validate_prompt_structure(prompt_data)


def main():
    """Função principal"""
    print_section_header("PUSH DE PROMPTS OTIMIZADOS PARA O LANGSMITH HUB")

    required_vars = ["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]
    if not check_env_vars(required_vars):
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")

    yaml_path = "prompts/bug_to_user_story_v2.yml"
    all_prompts = load_yaml(yaml_path)

    if not all_prompts:
        print(f"❌ Não foi possível carregar prompts de {yaml_path}")
        return 1

    all_valid = True

    for prompt_key, prompt_data in all_prompts.items():
        print(f"\nValidando '{prompt_key}'...")
        is_valid, errors = validate_prompt(prompt_data)

        if not is_valid:
            all_valid = False
            print(f"❌ Prompt '{prompt_key}' inválido:")
            for error in errors:
                print(f"   - {error}")
            continue

        print(f"✓ Prompt '{prompt_key}' válido")

        version = prompt_data.get("version", "v2")
        prompt_name = f"{username}/bug_to_user_story_{version}"

        print(f"\nFazendo push de '{prompt_name}'...")
        if not push_prompt_to_langsmith(prompt_name, prompt_data):
            all_valid = False

    if not all_valid:
        print("\n❌ Algumas operações falharam. Verifique os erros acima.")
        return 1

    print("\n✅ Todos os prompts foram publicados com sucesso!")
    print("\nPróximo passo:")
    print("  python src/evaluate.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
