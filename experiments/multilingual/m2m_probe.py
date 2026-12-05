"""Offline benchmark; not connected to production or iOS."""
import time
import json
import ctranslate2
from transformers import M2M100Tokenizer

def main():
    tokenizer = M2M100Tokenizer.from_pretrained("facebook/m2m100_418M")
    engine = ctranslate2.Translator("ct2_model", device="cpu", compute_type="int8")
    for source, target, sentence in [
        ("zh", "vi", "今天我们一起学习中文。"),
        ("vi", "en", "Hôm nay chúng ta học tiếng Trung."),
        ("th", "vi", "วันนี้อากาศดี"),
        ("id", "vi", "Saya sedang belajar bahasa Mandarin."),
        ("hi", "vi", "आज मौसम अच्छा है।"),
    ]:
        tokenizer.src_lang = source
        tokens = tokenizer.convert_ids_to_tokens(tokenizer.encode(sentence))
        prefix = tokenizer.convert_ids_to_tokens([tokenizer.get_lang_id(target)])
        start = time.monotonic()
        result = engine.translate_batch([tokens], target_prefix=[prefix], beam_size=4)[0].hypotheses[0]
        output = tokenizer.decode(tokenizer.convert_tokens_to_ids(result), skip_special_tokens=True)
        assert output.strip() and output.strip() != sentence.strip(), (source, target)
        print(json.dumps({"source":source,"target":target,"output":output,"ms":round((time.monotonic()-start)*1000)}, ensure_ascii=False))
if __name__ == "__main__":
    main()
