# Distance Vector project for CS 6250: Computer Networks
#
# This defines a DistanceVector (specialization of the Node class)
# that can run the Bellman-Ford algorithm. The TODOs are all related 
# to implementing BF. Students should modify this file as necessary,
# guided by the TODO comments and the assignment instructions. This 
# is the only file that needs to be modified to complete the project.
#
# Student code should NOT access the following members, otherwise they may violate
# the spirit of the project:
#
# topolink (parameter passed to initialization function)
# self.topology (link to the greater topology structure used for message passing)
#
# Copyright 2017 Michael D. Brown
# Based on prior work by Dave Lillethun, Sean Donovan, Jeffrey Randow, new VM fixes by Jared Scott and James Lohse.

from Node import *
from helpers import *


class DistanceVector(Node):
    
    def __init__(self, name, topolink, outgoing_links, incoming_links):
        """ Constructor. This is run once when the DistanceVector object is
        created at the beginning of the simulation. Initializing data structure(s)
        specific to a DV node is done here."""

        super(DistanceVector, self).__init__(name, topolink, outgoing_links, incoming_links)
        
        # TODO: Create any necessary data structure(s) to contain the Node's internal state / distance vector data
        self.dv: dict[str, int] = {}
        self.dv[self.name] = 0
        for neighbor in self.outgoing_links:
            self.dv[neighbor.name] = int(neighbor.weight)
        self.out_cost: dict[str, int] = {nbr.name: int(nbr.weight) for nbr in self.outgoing_links}

    def send_initial_messages(self):
        """ This is run once at the beginning of the simulation, after all
        DistanceVector objects are created and their links to each other are
        established, but before any of the rest of the simulation begins. You
        can have nodes send out their initial DV advertisements here. 

        Remember that links points to a list of Neighbor data structure.  Access
        the elements with .name or .weight """

        # TODO - Each node needs to build a message and send it to each of its neighbors
        # HINT: Take a look at the skeleton methods provided for you in Node.py
        msg = (self.name, dict(self.dv))
        for neighbor in self.neighbor_names:
            self.send_msg(msg, neighbor)


    def process_BF(self):
        """ This is run continuously (repeatedly) during the simulation. DV
        messages from other nodes are received here, processed, and any new DV
        messages that need to be sent to other nodes as a result are sent. """
        updated = False
        # Implement the Bellman-Ford algorithm here.  It must accomplish two tasks below:
        # TODO 1. Process queued messages       
        for msg in self.messages:
            sender = msg[0]
            sender_dv = msg[1]
            if sender not in self.out_cost:
                continue
            cost_to_sender = self.out_cost[sender]
            for key in sender_dv.keys():
                dest = key
                w = sender_dv[key]
                if dest == self.name:
                    continue
                if w == -99:
                    if self.dv.get(dest) != -99:
                        self.dv[dest] = -99
                        updated = True
                    continue
                w = int(w)
                candidate = w + cost_to_sender
                if dest in self.dv.keys():
                    cur = self.dv[dest]
                else:
                    cur = 10**9
                if cur == -99:
                    continue
                cur = int(cur)
                if candidate < cur:
                    self.dv[dest] = candidate
                    updated = True
        self.messages = []

        # TODO 2. Send neighbors updated distances               
        self.dv[self.name] = 0
        if updated:
            msg = (self.name, dict(self.dv))
            for neighbor in self.neighbor_names:
                self.send_msg(msg, neighbor)

    def log_distances(self):
        """ This function is called immedately after process_BF each round.  It 
        prints distances to the console and the log file in the following format (no whitespace either end):
        
        A:(A,0) (B,1) (C,-2)
        
        Where:
        A is the node currently doing the logging (self),
        B and C are neighbors, with vector weights 1 and 2 respectively
        NOTE: A0 shows that the distance to self is 0 """
        entries = []
        for dest in sorted(self.dv.keys()):
            entries.append(f"({dest},{self.dv[dest]})")
        add_entry(self.name, " ".join(entries))


