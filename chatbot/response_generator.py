from transformers import GPT2LMHeadModel, GPT2Tokenizer
import torch
import logging
import re

logger = logging.getLogger(__name__)

class ResponseGenerator:
    def __init__(self, model_name="gpt2"):
        self.tokenizer = GPT2Tokenizer.from_pretrained(model_name)
        self.model = GPT2LMHeadModel.from_pretrained(model_name)
        
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        
        logger.info(f"Initialized ResponseGenerator on {self.device}")

    def clean_response(self, text: str) -> str:
        """Clean up the generated response"""
        # Remove JSON-like structures
        text = re.sub(r'\{.*?\}', '', text)
        # Remove technical examples
        text = re.sub(r'Example:.*', '', text)
        # Remove multiple spaces
        text = ' '.join(text.split())
        # Capitalize first letter
        text = text[0].upper() + text[1:] if text else text
        # Ensure it ends with punctuation
        if text and text[-1] not in {'.', '!', '?'}:
            text += '.'
        return text.strip()

    def generate_response(self, context: str, max_new_tokens=100) -> str:
        try:
            inputs = self.tokenizer(
                context,
                return_tensors="pt",
                truncation=True,
                max_length=450,
                padding='max_length' if len(context) < 100 else True
            ).to(self.device)
            
            outputs = self.model.generate(
                inputs.input_ids,
                attention_mask=inputs.attention_mask,
                max_new_tokens=max_new_tokens,
                num_return_sequences=1,
                no_repeat_ngram_size=3,
                early_stopping=True,
                pad_token_id=self.tokenizer.eos_token_id,
                temperature=0.7,
                top_k=50,
                top_p=0.95
            )
            
            response = self.tokenizer.decode(
                outputs[0],
                skip_special_tokens=True
            )
            
            # Clean the response before returning
            return self.clean_response(response)
        
        except Exception as e:
            logger.error(f"Error in generate_response: {str(e)}")
            return "I'm having trouble generating a proper response. Please try again."