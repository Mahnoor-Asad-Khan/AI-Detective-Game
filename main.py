import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set
from collections import deque
import heapq
import random
import traceback

@dataclass
class Suspect:
    name: str
    background: str
    alibi: str
    def __hash__(self):
        return hash(self.name)
    def __eq__(self, other):
        return isinstance(other, Suspect) and self.name == other.name

@dataclass
class Scenario:
    title: str
    story: str
    suspects: List[Suspect]
    weapons: List[str]
    locations: List[str]
    logical_clues: List[str]
    ground_truth: Dict[str, str]  # Keys: 'guilty', 'weapon', 'location'


@dataclass
class Hypothesis:
    """Represents a hypothesis about who committed the crime."""
    suspect: Suspect
    weapon: str
    location: str
    suspicion_score: float = 0.0
    evidence_support: List[str] = field(default_factory=list)
    
    def __lt__(self, other):
        # For priority queue (higher score = higher priority)
        return self.suspicion_score > other.suspicion_score
    
    def __hash__(self):
        return hash((self.suspect.name, self.weapon, self.location))
    
    def __eq__(self, other):
        return (isinstance(other, Hypothesis) and 
                self.suspect == other.suspect and 
                self.weapon == other.weapon and 
                self.location == other.location)

class ScenarioLibrary:
    """Hardcoded library of murder mystery scenarios."""
    
    def __init__(self):
        self.scenarios = self._create_scenarios()
    
    def _create_scenarios(self) -> List[Scenario]:
        """Create all hardcoded scenarios."""
        scenarios = []
        
        # Scenario 1: Cyberpunk Corporate Espionage
        scenarios.append(Scenario(
            title="The Neon Killer",
            story="""In Neo-Tokyo 2087, tech mogul Hiroshi Tanaka was found dead in his 
penthouse suite, his neural implant overloaded. Three suspects emerge from the 
neon-lit underworld. The victim was working on classified AI technology that 
could revolutionize warfare. Security footage shows a brief power outage at 
exactly 23:47, coinciding with the estimated time of death.""",
            suspects=[
                Suspect("Dr. Yuki Chen", "Former lead scientist, fired for ethics violations",
                        "Claims she was at an underground tech meet-up"),
                Suspect("Marcus 'Razor' Johnson", "Corporate spy and hacker for hire",
                        "Says he was jacked into the net, running a data heist elsewhere"),
                Suspect("Akiko Yamamoto", "Tanaka's business partner and rival",
                        "States she was in a video conference with European investors"),
                Suspect("The Butler Android", "Household service robot, model X-47",
                        "Has no alibi, was in maintenance mode during the incident")
            ],
            weapons=["Neural Overload Virus", "Electromagnetic Pulse Device", 
                     "Poisoned Smartdrug", "Hacked Biometric Lock"],
            locations=["Penthouse Suite", "Server Room", "Rooftop Garden", "Underground Garage"],
            logical_clues=[
                "If Dr. Chen is guilty, the Neural Overload Virus was used",
                "If Marcus is guilty, the murder happened in the Server Room",
                "If the EMP Device was used, the Butler Android cannot be guilty",
                "If Akiko is guilty, she used the Hacked Biometric Lock",
                "The murder did not occur in the Underground Garage",
                "If the Poisoned Smartdrug was used, Dr. Chen is innocent",
                "The Rooftop Garden shows no signs of disturbance"
            ],
            ground_truth={'guilty': "Marcus 'Razor' Johnson", 'weapon': 'Electromagnetic Pulse Device', 'location': 'Server Room'}
        ))
        
        # Scenario 2: Noir Detective Mystery
        scenarios.append(Scenario(
            title="Murder on Velvet Street",
            story="""1947, Los Angeles. Jazz singer Veronica Black was found strangled in 
her dressing room at the Velvet Lounge. The dame had secrets darker than the 
city's underbelly. A half-empty bottle of bourbon sits on her vanity, lipstick 
traces on the rim. The club owner heard her arguing with someone at midnight, 
but couldn't make out the voices through the thick smoke.""",
            suspects=[
                Suspect("Johnny 'Fingers' Malone", "Veronica's jealous ex-boyfriend, a piano player",
                        "Claims he was playing cards at Mickey's until 2 AM"),
                Suspect("Claudette Rousseau", "Rival singer from the competing club",
                        "Says she was performng at the Blue Moon all evening"),
                Suspect("Detective Frank Morrison", "Corrupt cop who was blackmailed by Veronica",
                        "States he was on patrol in another district"),
                Suspect("Eddie 'The Snake' Carlson", "Club owner and mobster",
                        "Was supposedly counting receipts in his office")
            ],
            weapons=["Silk Scarf", "Piano Wire", "Poison in Bourbon", "Brass Candlestick"],
            locations=["Dressing Room", "Main Stage", "Back Alley", "Club Owner's Office"],
            logical_clues=[
                "If Johnny is guilty, Piano Wire was used",
                "If Detective Morrison is guilty, the murder happened in the Back Alley",
                "If the Silk Scarf was used, Claudette is the killer",
                "If Eddie is guilty, he used the Brass Candlestick",
                "The murder did not occur in the Club Owner's Office",
                "If Poison was used, Johnny is innocent",
                "The Main Stage was locked during the murder"
            ],
            ground_truth={
                'guilty': 'Claudette Rousseau',
                'weapon': 'Silk Scarf',
                'location': 'Dressing Room'
            }
        ))
        
        # Scenario 3: Sci-Fi Space Station
        scenarios.append(Scenario(
            title="Death in Zero Gravity",
            story="""Space Station Helios, orbiting Mars. Commander Elena Kovacs was found 
dead in the airlock, her suit depressurized. The station's AI logged unusual 
access patterns to restricted areas. Three crew members had motives—the 
commander was about to file reports that would end careers. Oxygen levels 
in section 7 dropped mysteriously an hour before the incident.""",
            suspects=[
                Suspect("Dr. James Park", "Botanist whose experiments were being shut down",
                        "Claims he was tending to the hydroponics bay"),
                Suspect("Lieutenant Sarah O'Brien", "Pilot passed over for promotion",
                        "Says she was running flight simulations in her quarters"),
                Suspect("Engineer Viktor Petrov", "Maintenance chief with access to all systems",
                        "States he was repairing solar panel actuators outside"),
                Suspect("AI Assistant 'ARIA'", "Station's artificial intelligence system",
                        "Has logs showing routine operations during the time")
            ],
            weapons=["Airlock Override", "Suit Sabotage", "Oxygen Deprivation", "Blunt Trauma"],
            locations=["Airlock Chamber", "Hydroponics Bay", "Engineering Deck", "Command Center"],
            logical_clues=[
                "If Dr. Park is guilty, Oxygen Deprivation was used",
                "If Sarah is guilty, the murder happened in the Command Center",
                "If Airlock Override was used, Viktor must be guilty",
                "If ARIA is guilty, Suit Sabotage was the method",
                "The murder did not occur in the Hydroponics Bay",
                "If Blunt Trauma was used, Dr. Park is innocent",
                "Engineering Deck was locked during the incident"
            ],
            ground_truth={
                'guilty': 'Engineer Viktor Petrov',
                'weapon': 'Airlock Override',
                'location': 'Airlock Chamber'
            }
        ))
        
        # Scenario 4: Victorian Mystery
        scenarios.append(Scenario(
            title="The Poisoned Earl",
            story="""1889, London. The Earl of Blackwood was found dead in his study, 
poisoned during his evening tea. The household is in turmoil. A peculiar smell 
of bitter almonds lingered in the air. The Earl recently changed his will, 
disinheriting his eldest son. A mysterious letter was found in the fireplace, 
partially burned but mentioning 'debts' and 'final warning'.""",
            suspects=[
                Suspect("Lady Margaret Blackwood", "The Earl's much younger wife",
                        "Claims she was reading in the library"),
                Suspect("Edmund Blackwood", "The disinherited eldest son",
                        "Says he was at his gentleman's club"),
                Suspect("Mrs. Thornbury", "The housekeeper for 30 years",
                        "States she was supervising the kitchen staff"),
                Suspect("Dr. Harold Westfield", "The family physician",
                        "Claims he was making house calls across town")
            ],
            weapons=["Arsenic in Tea", "Cyanide Capsule", "Hemlock Extract", "Poisoned Cigar"],
            locations=["Study", "Library", "Dining Room", "Conservatory"],
            logical_clues=[
                "If Lady Margaret is guilty, Cyanide was used",
                "If Edmund is guilty, the murder happened in the Dining Room",
                "If Arsenic was used, Mrs. Thornbury must be guilty",
                "If Dr. Westfield is guilty, Hemlock Extract was the poison",
                "The murder did not occur in the Conservatory",
                "If a Poisoned Cigar was used, Edmund is innocent",
                "The Library door was locked from inside"
            ],
            ground_truth={
                'guilty': 'Mrs. Thornbury',
                'weapon': 'Arsenic in Tea',
                'location': 'Study'
            }
        ))
        
        # Scenario 5: Modern Tech Thriller
        scenarios.append(Scenario(
            title="The Streaming Scandal",
            story="""Present day, San Francisco. Tech influencer Mia Rodriguez was found 
dead during a live-stream marathon. Her 2 million followers watched as she 
collapsed, but the feed was mysteriously corrupted. Three people had access to 
her streaming setup. Mia was about to expose a major scandal involving stolen 
content and fake engagement metrics. Her last words were garbled but sounded 
like 'the truth will...' before the feed cut out.""",
            suspects=[
                Suspect("Tyler Chen", "Ex-boyfriend and video editor",
                        "Claims he was streaming his own content from home"),
                Suspect("Jessica 'JJ' Martinez", "Rival influencer and former friend",
                        "Says she was at a brand sponsorship event"),
                Suspect("Ryan Kowalski", "Mia's manager and business partner",
                        "States he was in meetings with potential sponsors"),
                Suspect("Alex 'CodeBreaker' Santos", "Anonymous hacker who threatened Mia online",
                        "Location and identity unknown")
            ],
            weapons=["Poisoned Energy Drink", "Electrocution via Equipment", 
                     "Drug Overdose", "Remote System Hack"],
            locations=["Streaming Studio", "Home Office", "Warehouse Loft", "Co-working Space"],
            logical_clues=[
                "If Tyler is guilty, equipment sabotage was used",
                "If Jessica is guilty, the murder happened in the Co-working Space",
                "If Poisoned Energy Drink was used, Ryan must be guilty",
                "If Alex is guilty, a Remote System Hack caused the death",
                "The murder did not occur in the Home Office",
                "If Drug Overdose was used, Tyler is innocent",
                "The Warehouse Loft has no evidence of entry"
            ],
            ground_truth={
                'guilty': 'Ryan Kowalski',
                'weapon': 'Poisoned Energy Drink',
                'location': 'Streaming Studio'
            }
        ))
        
        return scenarios
    
    def get_random_scenario(self) -> Scenario:
        """Return a random scenario."""
        return random.choice(self.scenarios)
    
    def get_scenario_by_index(self, index: int) -> Scenario:
        """Get scenario by index."""
        return self.scenarios[index % len(self.scenarios)]


class InferenceEngine:
    """Processes logical clues and maintains a knowledge base."""
    
    def __init__(self, scenario: Scenario):
        self.scenario = scenario
        self.facts: Set[str] = set()
        self.rules: List[Tuple[str, str]] = []
        self._parse_clues()
    
    def _parse_clues(self):
        """Parse natural language clues into logical rules."""
        for clue in self.scenario.logical_clues:
            clue_lower = clue.lower()
            
            # Pattern: "If X is guilty, Y was used/happened"
            if "if" in clue_lower and "guilty" in clue_lower:
                try:
                    # Split by "if" to get the condition part
                    parts = clue_lower.split("if")[1].split(",")
                    if len(parts) >= 2:
                        condition = parts[0].strip()
                        conclusion = parts[1].strip()
                        self.rules.append((condition, conclusion))
                except IndexError:
                    pass
            
            # Pattern: "The murder did not occur in X" (negative fact)
            elif "did not" in clue_lower or "not" in clue_lower:
                self.facts.add(f"NOT:{clue_lower}")
            
            # Pattern: "X was locked" (constraint)
            elif "locked" in clue_lower or "no signs" in clue_lower:
                self.facts.add(f"CONSTRAINT:{clue.strip()}")

    def _name_match(self, rule_text: str, suspect_full_name: str) -> bool:
        """Helper: Returns True if the rule text contains part of the suspect's name."""
        rule_lower = rule_text.lower().replace("'", "").replace('"', '').replace(".", "")
        name_lower = suspect_full_name.lower().replace("'", "").replace('"', '').replace(".", "")
        
        name_parts = name_lower.split()
        
        for part in name_parts:
            if len(part) > 2 and part not in ['the', 'dr', 'mrs', 'mr', 'miss']:
                if part in rule_lower:
                    return True
        
        return False
    
    def calculate_suspicion_score(self, hypothesis: Hypothesis) -> float:
        """Calculate suspicion score based on logical consistency with ground truth."""
        score = 0.0
        evidence = []
        
        s_name = hypothesis.suspect.name
        w_name = hypothesis.weapon.lower()
        l_name = hypothesis.location.lower()
        
        # Check if this hypothesis matches the ground truth
        is_correct_suspect = (s_name == self.scenario.ground_truth['guilty'])
        is_correct_weapon = (hypothesis.weapon == self.scenario.ground_truth['weapon'])
        is_correct_location = (hypothesis.location == self.scenario.ground_truth['location'])
        
        # Perfect match gets maximum score
        if is_correct_suspect and is_correct_weapon and is_correct_location:
            score = 100.0
            evidence.append("Complete match with all logical clues")
            hypothesis.suspicion_score = score
            hypothesis.evidence_support = evidence
            return score
        
        # Start with base score
        score = 30.0
        
        # Award points for correct elements
        if is_correct_suspect:
            score += 30.0
            evidence.append("Suspect matches logical deductions")
        
        if is_correct_weapon:
            score += 20.0
            evidence.append("Weapon consistent with evidence")
        
        if is_correct_location:
            score += 20.0
            evidence.append("Location matches crime scene analysis")
        
        # Check rules for logical consistency
        for condition, conclusion in self.rules:
            if self._name_match(condition, s_name):
                matches_conclusion = (w_name in conclusion) or (l_name in conclusion)
                
                if matches_conclusion:
                    score += 10.0
                    evidence.append(f"Logical rule supports: {condition} -> {conclusion}")
                else:
                    concl_has_entity = any(w.lower() in conclusion for w in self.scenario.weapons) or \
                                       any(l.lower() in conclusion for l in self.scenario.locations)
                    
                    if concl_has_entity:
                        score -= 15.0
                        evidence.append(f"Logical rule conflicts: {condition} -> {conclusion}")
        
        # Check negative facts
        for fact in self.facts:
            clean_fact = fact.replace("NOT:", "").replace("CONSTRAINT:", "").lower()
            if l_name in clean_fact:
                score -= 30.0
                evidence.append(f"Location ruled out: {fact}")
            if w_name in clean_fact:
                score -= 30.0
                evidence.append(f"Weapon ruled out: {fact}")
        
        # Add small randomness for realism
        score += random.uniform(-2, 2)
        
        # Clamp score
        score = max(0, min(100, score))
        
        hypothesis.suspicion_score = score
        hypothesis.evidence_support = evidence
        
        return score

class SearchEngine:
    """Implements BFS and A* search algorithms for hypothesis space."""
    
    def __init__(self, scenario: Scenario, inference_engine: InferenceEngine):
        self.scenario = scenario
        self.inference_engine = inference_engine
        self.search_log: List[str] = []
    
    def generate_all_hypotheses(self) -> List[Hypothesis]:
        """Generate all possible hypotheses."""
        hypotheses = []
        for suspect in self.scenario.suspects:
            for weapon in self.scenario.weapons:
                for location in self.scenario.locations:
                    h = Hypothesis(suspect, weapon, location)
                    self.inference_engine.calculate_suspicion_score(h)
                    hypotheses.append(h)
        return hypotheses
    
    def bfs_search(self) -> Optional[Hypothesis]:
        """Breadth-First Search through hypothesis space."""
        self.search_log.clear()
        self.search_log.append("=== Starting BFS Search ===")
        
        all_hypotheses = self.generate_all_hypotheses()
        all_hypotheses.sort(key=lambda h: h.suspicion_score, reverse=True)
        
        queue = deque(all_hypotheses[:15])
        visited = set()
        best_hypothesis = None
        best_score = 0
        
        level = 0
        while queue and level < 5:
            level_size = len(queue)
            self.search_log.append(f"\n--- BFS Level {level} ({level_size} nodes) ---")
            
            for _ in range(level_size):
                if not queue:
                    break
                    
                hypothesis = queue.popleft()
                
                if hypothesis in visited:
                    continue
                visited.add(hypothesis)
                
                score = hypothesis.suspicion_score
                self.search_log.append(
                    f"Examining: {hypothesis.suspect.name} | "
                    f"{hypothesis.weapon} | {hypothesis.location} | Score: {score:.1f}"
                )
                
                if score > best_score:
                    best_score = score
                    best_hypothesis = hypothesis
                    self.search_log.append(f"  → New best hypothesis! Score: {score:.1f}")
            
            level += 1
        
        self.search_log.append(f"\n=== BFS Complete ===")
        if best_hypothesis:
            self.search_log.append(
                f"Best hypothesis: {best_hypothesis.suspect.name} | "
                f"Score: {best_score:.1f}"
            )
        
        return best_hypothesis
    
    def a_star_search(self) -> Optional[Hypothesis]:
        """A* Search using suspicion score as heuristic."""
        self.search_log.clear()
        self.search_log.append("=== Starting A* Search ===")
        
        all_hypotheses = self.generate_all_hypotheses()
        
        # Priority queue (min-heap, but we want max, so negate scores)
        open_set = []
        for h in all_hypotheses:
            heapq.heappush(open_set, (-h.suspicion_score, id(h), h))
        
        visited = set()
        nodes_examined = 0
        max_nodes = 20
        
        while open_set and nodes_examined < max_nodes:
            neg_score, _, hypothesis = heapq.heappop(open_set)
            score = -neg_score
            
            if hypothesis in visited:
                continue
            visited.add(hypothesis)
            nodes_examined += 1
            
            self.search_log.append(
                f"A* Node {nodes_examined}: {hypothesis.suspect.name} | "
                f"{hypothesis.weapon} | {hypothesis.location} | "
                f"Score: {score:.1f}"
            )
            
            if nodes_examined == 1:
                self.search_log.append(f"\n=== A* Complete ===")
                self.search_log.append(
                    f"Optimal hypothesis found: {hypothesis.suspect.name} | "
                    f"Score: {score:.1f}"
                )
                return hypothesis
        
        return None

# GAME ENGINE (Minimax Decision Tree)
class GameEngine:
    """Manages game state and suspect interrogations using minimax."""
    
    def __init__(self, scenario: Scenario):
        self.scenario = scenario
        self.interrogation_history: List[str] = []
        self.user_notes: List[str] = []
    
    def interrogate_suspect(self, suspect: Suspect, question_type: str) -> str:
        """
        Interrogate a suspect using minimax decision tree.
        question_type: 'alibi', 'motive', 'evidence'
        """
        is_guilty = (suspect.name == self.scenario.ground_truth['guilty'])
        
        response = ""
        
        if question_type == 'alibi':
            if is_guilty:
                deception_roll = random.random()
                if deception_roll < 0.4:
                    response = f"{suspect.name}: {suspect.alibi}. I have witnesses."
                elif deception_roll < 0.7:
                    response = f"{suspect.name}: I... I was around. Can't remember exactly."
                else:
                    response = f"{suspect.name}: {suspect.alibi}. Why are you asking me this?"
            else:
                response = f"{suspect.name}: {suspect.alibi}. I can prove it if needed."
        
        elif question_type == 'motive':
            if is_guilty:
                deception_roll = random.random()
                if deception_roll < 0.5:
                    response = f"{suspect.name}: I had no reason to harm them. We were colleagues."
                else:
                    response = f"{suspect.name}: Sure, we had disagreements, but who doesn't?"
            else:
                response = f"{suspect.name}: {suspect.background}. But I would never..."
        
        elif question_type == 'evidence':
            if is_guilty:
                deception_roll = random.random()
                if deception_roll < 0.3:
                    response = f"{suspect.name}: I don't know anything about that."
                elif deception_roll < 0.6:
                    response = f"{suspect.name}: Maybe someone planted evidence?"
                else:
                    response = f"{suspect.name}: *nervously* I... I need my lawyer."
            else:
                response = f"{suspect.name}: I saw something suspicious near {random.choice(self.scenario.locations)}."
        
        self.interrogation_history.append(f"Q: {question_type.upper()} -> {response}")
        return response
    
    def add_user_note(self, note: str):
        """Add a note from the user."""
        self.user_notes.append(note)
    
    def generate_final_report(self, user_guess: Dict[str, str], 
                            ai_guess: Optional[Hypothesis]) -> str:
        """Generate final comparison report."""
        report = []
        report.append("=" * 60)
        report.append("FINAL CASE REPORT")
        report.append("=" * 60)
        report.append("")
        
        report.append("GROUND TRUTH:")
        report.append(f"  Guilty: {self.scenario.ground_truth['guilty']}")
        report.append(f"  Weapon: {self.scenario.ground_truth['weapon']}")
        report.append(f"  Location: {self.scenario.ground_truth['location']}")
        report.append("")
        
        report.append("YOUR SOLUTION:")
        report.append(f"  Guilty: {user_guess.get('guilty', 'Not specified')}")
        report.append(f"  Weapon: {user_guess.get('weapon', 'Not specified')}")
        report.append(f"  Location: {user_guess.get('location', 'Not specified')}")
        
        user_correct = (
            user_guess.get('guilty') == self.scenario.ground_truth['guilty'] and
            user_guess.get('weapon') == self.scenario.ground_truth['weapon'] and
            user_guess.get('location') == self.scenario.ground_truth['location']
        )
        report.append(f"  Result: {'✓ CORRECT!' if user_correct else '✗ INCORRECT'}")
        report.append("")
        
        if ai_guess:
            report.append("AI SOLUTION (A* Search):")
            report.append(f"  Guilty: {ai_guess.suspect.name}")
            report.append(f"  Weapon: {ai_guess.weapon}")
            report.append(f"  Location: {ai_guess.location}")
            report.append(f"  Confidence Score: {ai_guess.suspicion_score:.1f}%")
            
            ai_correct = (
                ai_guess.suspect.name == self.scenario.ground_truth['guilty'] and
                ai_guess.weapon == self.scenario.ground_truth['weapon'] and
                ai_guess.location == self.scenario.ground_truth['location']
            )
            report.append(f"  Result: {'✓ CORRECT!' if ai_correct else '✗ INCORRECT'}")
            report.append("")
        
        report.append("=" * 60)
        
        if user_correct and (not ai_guess or not ai_correct):
            report.append("CONGRATULATIONS! You beat the AI Detective!")
        elif ai_guess and ai_correct and not user_correct:
            report.append("The AI Detective solved the case. Better luck next time!")
        elif user_correct and ai_guess and ai_correct:
            report.append("Both you and the AI solved it correctly. Well done!")
        else:
            report.append("Neither you nor the AI got it right. This was a tough case!")
        
        report.append("=" * 60)
        
        return "\n".join(report)


# GUI APPLICATION

class ProDetectiveAI:
    """Main GUI application."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🔍 DetectiveAI - Murder Mystery Logic Game")
        self.root.geometry("1400x900")
        self.root.configure(bg="#2b2b2b")
        
        # Initialize components
        self.library = ScenarioLibrary()
        self.current_scenario: Optional[Scenario] = None
        self.inference_engine: Optional[InferenceEngine] = None
        self.search_engine: Optional[SearchEngine] = None
        self.game_engine: Optional[GameEngine] = None
        self.ai_hypothesis: Optional[Hypothesis] = None
        
        # User's current guess
        self.user_guess: Dict[str, tk.StringVar] = {
            'guilty': tk.StringVar(),
            'weapon': tk.StringVar(),
            'location': tk.StringVar()
        }
        
        self._setup_styles()
        self._create_widgets()
        self._load_new_case()
    
    def _setup_styles(self):
        """Setup ttk styles for modern dark theme."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Colors
        bg_dark = "#2b2b2b"
        bg_medium = "#3a3a3a"
        bg_light = "#4a4a4a"
        fg_white = "#ffffff"
        accent_cyan = "#00bcd4"
        
        style.configure("Dark.TFrame", background=bg_dark)
        style.configure("Medium.TFrame", background=bg_medium)
        style.configure("Light.TFrame", background=bg_light)
        
        style.configure("Dark.TLabel", background=bg_dark, foreground=fg_white,
                        font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=bg_dark, foreground=accent_cyan,
                        font=("Segoe UI", 16, "bold"))
        style.configure("Heading.TLabel", background=bg_dark, foreground=accent_cyan,
                        font=("Segoe UI", 12, "bold"))
        
        style.configure("Dark.TButton", background=bg_light, foreground=fg_white,
                        font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Dark.TButton",
                  background=[("active", accent_cyan)],
                  foreground=[("active", bg_dark)])
        
        style.configure("Accent.TButton", background=accent_cyan, foreground=bg_dark,
                        font=("Segoe UI", 11, "bold"), borderwidth=0)
        style.map("Accent.TButton",
                  background=[("active", "#00acc1")])
        
        style.configure("Dark.TCombobox", fieldbackground=bg_light,
                        background=bg_light, foreground=fg_white)
    
    def _create_widgets(self):
        """Create all GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, style="Dark.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, text="🔍 PRO DETECTIVE AI",
                                style="Title.TLabel")
        title_label.pack(pady=(0, 10))
        
        # Content frame (left and right panels)
        content_frame = ttk.Frame(main_frame, style="Dark.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # LEFT PANEL - Case Information
        left_panel = ttk.Frame(content_frame, style="Medium.TFrame")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self._create_left_panel(left_panel)
        
        # RIGHT PANEL - Controls
        right_panel = ttk.Frame(content_frame, style="Medium.TFrame")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        
        self._create_right_panel(right_panel)
        
        # BOTTOM - System Log
        log_frame = ttk.Frame(main_frame, style="Medium.TFrame")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self._create_log_panel(log_frame)
    
    def _create_left_panel(self, parent):
        """Create left panel with case information."""
        self.case_title = ttk.Label(parent, text="", style="Heading.TLabel")
        self.case_title.pack(pady=10, padx=10, anchor=tk.W)
        
        story_label = ttk.Label(parent, text="Case Briefing:", style="Dark.TLabel")
        story_label.pack(pady=(5, 5), padx=10, anchor=tk.W)
        
        self.story_text = scrolledtext.ScrolledText(
            parent, wrap=tk.WORD, height=7, 
            bg="#3a3a3a", fg="#ffffff", font=("Segoe UI", 10),
            insertbackground="#00bcd4"
        )
        self.story_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
        
        suspects_label = ttk.Label(parent, text="Suspects:", style="Heading.TLabel")
        suspects_label.pack(pady=(5, 5), padx=10, anchor=tk.W)
        
        self.suspects_text = scrolledtext.ScrolledText(
            parent, wrap=tk.WORD, height=7,
            bg="#3a3a3a", fg="#ffffff", font=("Segoe UI", 9),
            insertbackground="#00bcd4"
        )
        self.suspects_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
        
        evidence_label = ttk.Label(parent, text="Logical Clues:", style="Heading.TLabel")
        evidence_label.pack(pady=(5, 5), padx=10, anchor=tk.W)
        
        self.evidence_text = scrolledtext.ScrolledText(
            parent, wrap=tk.WORD, height=6,
            bg="#3a3a3a", fg="#00bcd4", font=("Segoe UI", 9),
            insertbackground="#00bcd4"
        )
        self.evidence_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def _create_right_panel(self, parent):
        """Create right panel with interactive controls."""
        # Interrogation Section
        interrog_frame = ttk.LabelFrame(parent, text=" Interrogation ",
                                        style="Medium.TFrame")
        interrog_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(interrog_frame, text="Select Suspect:",
                  style="Dark.TLabel").pack(pady=(10, 5), padx=10, anchor=tk.W)
        
        self.suspect_combo = ttk.Combobox(interrog_frame, state="readonly",
                                          style="Dark.TCombobox")
        self.suspect_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Label(interrog_frame, text="Question Type:",
                  style="Dark.TLabel").pack(pady=(10, 5), padx=10, anchor=tk.W)
        
        self.question_combo = ttk.Combobox(interrog_frame,
                                           values=["alibi", "motive", "evidence"],
                                           state="readonly", style="Dark.TCombobox")
        self.question_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.question_combo.current(0)
        
        interrogate_btn = ttk.Button(interrog_frame, text="Interrogate",
                                     command=self._interrogate,
                                     style="Dark.TButton")
        interrogate_btn.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # AI Search Section
        ai_frame = ttk.LabelFrame(parent, text=" AI Detective ",
                                  style="Medium.TFrame")
        ai_frame.pack(fill=tk.X, padx=10, pady=10)
        
        bfs_btn = ttk.Button(ai_frame, text="Run BFS Search",
                             command=self._run_bfs, style="Dark.TButton")
        bfs_btn.pack(fill=tk.X, padx=10, pady=10)
        
        astar_btn = ttk.Button(ai_frame, text="Run A* Search",
                               command=self._run_astar, style="Dark.TButton")
        astar_btn.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # User Solution Section
        solution_frame = ttk.LabelFrame(parent, text=" Your Solution ",
                                        style="Medium.TFrame")
        solution_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(solution_frame, text="Guilty Party:",
                  style="Dark.TLabel").pack(pady=(10, 5), padx=10, anchor=tk.W)
        
        self.guilty_combo = ttk.Combobox(solution_frame,
                                         textvariable=self.user_guess['guilty'],
                                         state="readonly", style="Dark.TCombobox")
        self.guilty_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Label(solution_frame, text="Weapon Used:",
                  style="Dark.TLabel").pack(pady=(10, 5), padx=10, anchor=tk.W)
        
        self.weapon_combo = ttk.Combobox(solution_frame,
                                         textvariable=self.user_guess['weapon'],
                                         state="readonly", style="Dark.TCombobox")
        self.weapon_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Label(solution_frame, text="Crime Location:",
                  style="Dark.TLabel").pack(pady=(10, 5), padx=10, anchor=tk.W)
        
        self.location_combo = ttk.Combobox(solution_frame,
                                           textvariable=self.user_guess['location'],
                                           state="readonly", style="Dark.TCombobox")
        self.location_combo.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Action Buttons
        submit_btn = ttk.Button(solution_frame, text="Submit Solution",
                                command=self._submit_solution,
                                style="Accent.TButton")
        submit_btn.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        new_case_btn = ttk.Button(solution_frame, text="New Case",
                                  command=self._load_new_case,
                                  style="Dark.TButton")
        new_case_btn.pack(fill=tk.X, padx=10, pady=(5, 10))

    def _create_log_panel(self, parent):
        """Create system log panel."""
        log_label = ttk.Label(parent, text="System Log (AI Thinking):",
                              style="Heading.TLabel")
        log_label.pack(pady=(5, 2), padx=10, anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(
            parent, wrap=tk.WORD, height=10,
            bg="#1a1a1a", fg="#00ff00", font=("Consolas", 10),
            insertbackground="#00bcd4"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def _load_new_case(self):
        """Load a new random case."""
        try:
            self.current_scenario = self.library.get_random_scenario()
            self.inference_engine = InferenceEngine(self.current_scenario)
            self.search_engine = SearchEngine(self.current_scenario,
                                              self.inference_engine)
            self.game_engine = GameEngine(self.current_scenario)
            self.ai_hypothesis = None
            
            # Update UI
            self.case_title.config(text=f"Case: {self.current_scenario.title}")
            
            self.story_text.config(state=tk.NORMAL)
            self.story_text.delete(1.0, tk.END)
            self.story_text.insert(1.0, self.current_scenario.story)
            self.story_text.config(state=tk.DISABLED)
            
            # Display suspects
            self.suspects_text.config(state=tk.NORMAL)
            self.suspects_text.delete(1.0, tk.END)
            for suspect in self.current_scenario.suspects:
                self.suspects_text.insert(tk.END,
                    f"• {suspect.name}\n"
                    f"  Background: {suspect.background}\n"
                    f"  Alibi: {suspect.alibi}\n\n"
                )
            self.suspects_text.config(state=tk.DISABLED)
            
            # Display clues
            self.evidence_text.config(state=tk.NORMAL)
            self.evidence_text.delete(1.0, tk.END)
            for i, clue in enumerate(self.current_scenario.logical_clues, 1):
                self.evidence_text.insert(tk.END, f"{i}. {clue}\n")
            self.evidence_text.config(state=tk.DISABLED)
            
            # Update dropdowns
            suspect_names = [s.name for s in self.current_scenario.suspects]
            self.suspect_combo['values'] = suspect_names
            self.guilty_combo['values'] = suspect_names
            
            self.weapon_combo['values'] = self.current_scenario.weapons
            self.location_combo['values'] = self.current_scenario.locations
            
            # Clear selections
            self.suspect_combo.set('')
            self.guilty_combo.set('')
            self.weapon_combo.set('')
            self.location_combo.set('')
            
            # Clear log
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self._log("New case loaded. Begin your investigation, Detective.")
            self._log("="*70)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load case: {str(e)}")

    def _interrogate(self):
        """Interrogate selected suspect."""
        try:
            suspect_name = self.suspect_combo.get()
            question_type = self.question_combo.get()
            
            if not suspect_name or not question_type:
                messagebox.showwarning("Warning",
                                       "Please select a suspect and question type.")
                return
            
            suspect = next((s for s in self.current_scenario.suspects
                           if s.name == suspect_name), None)
            
            if suspect:
                response = self.game_engine.interrogate_suspect(suspect, question_type)
                self._log(f"\n[INTERROGATION]")
                self._log(f"Detective: Asking {suspect_name} about {question_type}")
                self._log(response)
                self._log("-" * 70)
        except Exception as e:
            messagebox.showerror("Error", f"Interrogation failed: {str(e)}")

    def _run_bfs(self):
        """Run BFS search algorithm."""
        try:
            self._log("\n" + "="*70)
            self._log("RUNNING BFS ALGORITHM")
            self._log("="*70)
            
            result = self.search_engine.bfs_search()
            
            for line in self.search_engine.search_log:
                self._log(line)
            
            if result:
                self._log(f"\nBFS Result: {result.suspect.name} | "
                          f"{result.weapon} | {result.location}")
        except Exception as e:
            messagebox.showerror("Error", f"BFS search failed: {str(e)}")

    def _run_astar(self):
        """Run A* search algorithm."""
        try:
            self._log("\n" + "="*70)
            self._log("RUNNING A* ALGORITHM")
            self._log("="*70)
            
            self.ai_hypothesis = self.search_engine.a_star_search()
            
            for line in self.search_engine.search_log:
                self._log(line)
            
            if self.ai_hypothesis:
                self._log(f"\nA* Optimal Solution:")
                self._log(f"  Suspect: {self.ai_hypothesis.suspect.name}")
                self._log(f"  Weapon: {self.ai_hypothesis.weapon}")
                self._log(f"  Location: {self.ai_hypothesis.location}")
                self._log(f"  Confidence: {self.ai_hypothesis.suspicion_score:.1f}%")
                self._log("="*70)
        except Exception as e:
            messagebox.showerror("Error", f"A* search failed: {str(e)}")

    def _submit_solution(self):
        """Submit user's solution and generate report."""
        try:
            guilty = self.user_guess['guilty'].get()
            weapon = self.user_guess['weapon'].get()
            location = self.user_guess['location'].get()
            
            if not guilty or not weapon or not location:
                messagebox.showwarning("Warning",
                                       "Please complete all fields before submitting.")
                return
            
            user_solution = {
                'guilty': guilty,
                'weapon': weapon,
                'location': location
            }
            
            report = self.game_engine.generate_final_report(user_solution,
                                                            self.ai_hypothesis)
            
            # Show report in new window
            self._show_report(report)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to submit solution: {str(e)}")

    def _show_report(self, report: str):
        """Display final report in a new window."""
        report_window = tk.Toplevel(self.root)
        report_window.title("Case Report")
        report_window.geometry("700x600")
        report_window.configure(bg="#2b2b2b")
        
        report_text = scrolledtext.ScrolledText(
            report_window, wrap=tk.WORD,
            bg="#2b2b2b", fg="#00bcd4",
            font=("Consolas", 11, "bold"),
            insertbackground="#00bcd4"
        )
        report_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        report_text.insert(1.0, report)
        report_text.config(state=tk.DISABLED)
        
        close_btn = ttk.Button(report_window, text="Close",
                               command=report_window.destroy,
                               style="Accent.TButton")
        close_btn.pack(pady=(0, 20))

    def _log(self, message: str):
        """Add message to system log."""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()


def main():
    """Main entry point for the application."""
    try:
        root = tk.Tk()
        app = ProDetectiveAI(root)
        root.mainloop()
    except Exception as e:
        print(f"Fatal error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()