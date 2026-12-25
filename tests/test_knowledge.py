from app.tools.knowledge_tool import (
    search_knowledge_base
)

result = search_knowledge_base.invoke({
    "query": "What is the return policy?"
})

print(result)