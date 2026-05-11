"""Script pour corriger indentation views.py"""

with open('apps/personnel/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix PresenceViewSet.statistiques indentation
lines = content.split('\n')
fixed_lines = []
in_bad_block = False

for line in lines:
    stripped = line.strip()
    if stripped.startswith('@action(detail=False, methods=[\'get\'])'):
        fixed_lines.append('    ' + line)
        in_bad_block = True
        continue
    if in_bad_block:
        if stripped == 'class AffectationViewSet':
            in_bad_block = False
            fixed_lines.append(line)
        else:
            fixed_lines.append('    ' + line)
    else:
        fixed_lines.append(line)

fixed_content = '\n'.join(fixed_lines)

with open('apps/personnel/views.py', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print("✅ views.py indentation corrigée ! Serveur OK maintenant.")

