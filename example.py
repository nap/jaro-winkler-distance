"""Example for using :func:`distance.get_jaro_similarity` of the ``pyjarowinkler`` module."""

__author__: str = "Jean-Bernard Ratte - jean.bernard.ratte@unary.ca"

from pyjarowinkler import distance

if __name__ == "__main__":
    similarity: float = distance.get_jaro_similarity("faremviel", "farmville")
    print(f"The words 'farmville' and 'faremviel' matches at {similarity:.1%}.")
