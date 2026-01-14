import random
import string

def gerar_senha(tamanho, incluir_maiusculas=True, incluir_numeros=True, incluir_simbolos=True):
    caracteres = string.ascii_lowercase
    
    if incluir_maiusculas:
        caracteres += string.ascii_uppercase
    
    if incluir_numeros:
        caracteres += string.digits
    
    if incluir_simbolos:
        caracteres += string.punctuation
    
    if not caracteres:
        print("Erro: Nenhum tipo de caractere foi selecionado!")
        return None
    
    senha = ''.join(random.choice(caracteres) for _ in range(tamanho))
    return senha

print("=== Gerador de Senha ===\n")

tamanho = int(input("Quantos caracteres deseja na senha? (padrão: 16): ") or "16")

maiusculas = input("Incluir letras maiúsculas? (s/n, padrão: s): ").lower() != 'n'
numeros = input("Incluir números? (s/n, padrão: s): ").lower() != 'n'
simbolos = input("Incluir símbolos? (s/n, padrão: s): ").lower() != 'n'

senha_gerada = gerar_senha(tamanho, maiusculas, numeros, simbolos)

if senha_gerada:
    print(f"\nSua nova senha é: {senha_gerada}")