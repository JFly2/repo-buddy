from openai import AsyncOpenAI
from app.config import settings
from app.schemas.ai_review import AIReviewResult


class AIClient:

    def __init__(self, key: str | None):
        self.key = key or settings.OPENAI_API_KEY
        self.client = AsyncOpenAI(api_key=self.key)

    async def review_pull_request(
            self,
            title: str,
            author: str,
            base_branch: str,
            head_branch: str,
            diff: str
    ) -> AIReviewResult:

        system_rules: str = """
        
         you are an automated code reviewer
         analyze ONLY the supplied PR diff
         
         look for:  
         bugs
         security vulnerabilities
         missing/error-prone edge cases
         missing tests
         maintainability problems
         significant code-quality issues
         
         avoid: 
         trivial nitpicks
         inventing issues not supported by diff
         
         findings should include:
          category
          severity
          file path
          line number when identifiable
          title
          explanation
          suggested fix
          
         """

        user_input = f"""
        Pull Request Title: {title}
        Author: {author}
        Base Branch: {base_branch}
        Head Branch: {head_branch}
        
        Diff:
        {diff}
        """

        response = await self.client.responses.parse(
            model=settings.OPENAI_MODEL,
            instructions=system_rules,
            input=user_input,
            text_format=AIReviewResult
        )

        result = response.output_parsed

        if result is None:
            raise RuntimeError("OpenAI returned no parsed review")


        return result







