from unittest.mock import patch,Mock



from maintenance_graph import *










def test_answer_handler():
    answer="test_answer"
    question="总体故障率是多少？"

    sql_evidence = [{"failure_rate_percent": 3.39}]

    expected_state = {
        "question": question,
        "route": "sql",
        "evidence": sql_evidence
    }

    sql_handler = Mock(return_value=sql_evidence)
    rag_handler = Mock(return_value=[])
    answer_handler = Mock(return_value="test_answer")

    graph=build_graph(sql_handler,rag_handler,answer_handler)

    result = graph.invoke({"question": question, "evidence": []})
    sql_handler.assert_called_once_with(question)
    rag_handler.assert_not_called()

    answer_handler.assert_called_once_with(expected_state)
    assert result["answer"] == answer

