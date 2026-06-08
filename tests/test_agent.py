import pytest
from unittest.mock import patch, MagicMock
from src.agent import answer


def _mock_message(text="Resposta de teste.", input_tokens=500, output_tokens=100):
    msg = MagicMock()
    msg.content = [MagicMock(text=text)]
    msg.usage.input_tokens = input_tokens
    msg.usage.output_tokens = output_tokens
    return msg


def _mock_chunks():
    return [
        {
            "text": "Colaboradores têm 30 dias de férias após 12 meses.",
            "source_file": "Manual_RH_NorteVerde.pdf",
            "tenant": "nortverde",
            "distance": 0.1,
        }
    ]


def test_answer_retorna_campos_obrigatorios():
    with patch("src.agent.retrieve", return_value=_mock_chunks()), \
         patch("src.agent.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = _mock_message()
        result = answer("nortverde", "Quantos dias de férias tenho?")

    assert "resposta" in result
    assert "documentos_recuperados" in result
    assert "latencia_ms" in result
    assert "custo_estimado_USD" in result
    assert "tokens_input" in result
    assert "tokens_output" in result


def test_answer_inclui_arquivo_de_origem():
    with patch("src.agent.retrieve", return_value=_mock_chunks()), \
         patch("src.agent.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = _mock_message()
        result = answer("nortverde", "Férias?")

    assert "Manual_RH_NorteVerde.pdf" in result["documentos_recuperados"]


def test_answer_calcula_custo_corretamente():
    with patch("src.agent.retrieve", return_value=_mock_chunks()), \
         patch("src.agent.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = _mock_message(
            input_tokens=1000, output_tokens=200
        )
        result = answer("nortverde", "Pergunta")

    # (1000 * 0.0000008) + (200 * 0.000004) = 0.0008 + 0.0008 = 0.0016
    assert abs(result["custo_estimado_USD"] - 0.0016) < 0.0001


def test_answer_latencia_e_positiva():
    with patch("src.agent.retrieve", return_value=_mock_chunks()), \
         patch("src.agent.anthropic.Anthropic") as MockClient:
        MockClient.return_value.messages.create.return_value = _mock_message()
        result = answer("nortverde", "Pergunta")

    assert result["latencia_ms"] >= 0