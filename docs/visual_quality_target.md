# Visual Quality Target

Reference direction: storyboard-led animated short films for children and family
stories, with original comic/storybook characters, readable acting, consistent
identity and real image-to-video motion.

The target is not to copy any studio, brand, character or video. The target is
the production standard:

- Storyboard first: every scene must have clear staging, subject, action,
  camera distance and emotional beat before image generation.
- Character continuity: the protagonist keeps the same age, face family,
  wardrobe logic, silhouette and color language across scenes.
- Original premium animation look: expressive comic/storybook characters,
  painted backgrounds, clean linework, warm theatrical lighting and no brand
  imitation.
- Hero objects are readable: small story objects must be large enough to
  identify in a thumbnail and must not become incidental background noise.
- No generated text: frames must not contain captions, watermarks, fake UI,
  typography, credits or signs unless explicitly required by the story.
- Video readiness: still images should be composed for later animation, with
  clear foreground/background separation and motion intent per scene.
- Cost discipline: use self-hosted ComfyUI/RunPod FLUX.2 Klein as the first
  image tier; keep SDXL/IP-Adapter as a measured fallback and escalate to paid
  APIs only after a recorded semantic failure.

Current first model target:

- Provider: ComfyUI on RunPod Serverless
- Model family: FLUX.2 Klein Base 4B
- Diffusion filename: `flux-2-klein-base-4b.safetensors`
- Text encoder: `qwen_3_4b.safetensors`
- VAE: `flux2-vae.safetensors`
- Core loaders: `UNETLoader`, `CLIPLoader(type=flux2)`, `VAELoader`
- Intended visual style: `comic_storybook`
- License: Apache 2.0 for the 4B model family

Fallback and reference-control stack:

- FLUX.2 native image editing and multi-reference conditioning are the target
  continuity layer after the text-to-image semantic gate passes.
- IP-Adapter Plus SDXL remains the rollback path for approved references.
- ControlNet Depth controls staging and hero-object placement.
- Inpainting limits object repairs to the rejected region.
- An optional original/licensed style LoRA may stabilize the film's visual
  language. It is never used as a replacement for the base model or for
  object-specific references.
- Treat all model and training-data choices as commercial-use choices. Do not
  use non-commercial checkpoints in publishable or monetizable runs.

Rollout gate:

- Keep `COMFYUI_MODEL_FAMILY=sdxl` in the active environment until a temporary
  FLUX.2 endpoint passes the semantic smoke.
- Run `scripts/smoke_comfyui_flux2_klein.py` against that endpoint.
- Switch the active endpoint and set `COMFYUI_MODEL_FAMILY=flux2_klein` only
  after the generated frame passes both automated semantic QA and human review.

Acceptance bar for the next image test:

- Each scene must visibly match the scene contract.
- Main character identity must remain coherent across scenes.
- Required small object must be legible without zooming.
- No text/artifacts/watermarks.
- Style must stay comic/storybook across all scenes.
- Quality score should stay above the configured semantic gate before publish.

## Direção artística delegada

O módulo `open3d_implementation/core/artistic_review.py` define a avaliação
de imagem, clipe e corte final. A direção usa a mídia candidata, o roteiro,
o storyboard e as referências aprovadas do elenco e do estilo. Em vídeo,
o parecer sobre movimento, montagem ou áudio precisa citar evidências
com posição no tempo. Quadros estáticos permitem avaliar composição e
continuidade visual. A avaliação da atuação em movimento e do sincronismo
requer o vídeo e o áudio aplicável.

Na integração com o Eve, monte `ReviewTarget` a partir do SHA-256 do
artefato e do contrato de direção, incluindo as referências vigentes.
Envie `director_prompt` e as mídias a um avaliador multimodal com acesso
autorizado. Use `decide` com o relatório estruturado, o resultado técnico,
os hashes atuais e a autorização de geração fornecida pelo executor.
Registre o diretor como autor da decisão e grave a versão da rubrica, os
critérios e os motivos junto ao recibo. Verifique os hashes sob o mesmo
lock usado para gravar a decisão.

- `approve` libera somente a próxima etapa prevista para aquele artefato.
- `regenerate` encaminha os ajustes aos geradores da etapa reprovada. A
  tentativa nova recebe um identificador próprio e passa por QA e direção.
  Preserve as cenas aceitas e reconcilie recibos pendentes antes de emitir
  uma nova solicitação.
- `blocked` registra a dependência técnica, a evidência que falta ou o
  limite atingido. A geração segue os limites de tentativas e consumo do
  executor, e a fila pode avançar com cenas independentes.

O módulo entrega o parecer para o serviço que controla a fila e as
reservas de geração. As duas integrações necessárias são o avaliador
multimodal e o executor vigente da Sala de Curadoria. Antes de atestar
qualidade artística, execute avaliações com exemplos já aprovados e
reprovados do próprio filme.
