// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

import {ERC20} from "@openzeppelin/contracts@5.1.0/token/ERC20/ERC20.sol";
import {ERC20Capped} from "@openzeppelin/contracts@5.1.0/token/ERC20/extensions/ERC20Capped.sol";
import {Ownable} from "@openzeppelin/contracts@5.1.0/access/Ownable.sol";
import {Ownable2Step} from "@openzeppelin/contracts@5.1.0/access/Ownable2Step.sol";

/// @title LAKALIMAX
/// @notice Every issue is tied to a real event in the life of Kalima the camel.
/// The total can never exceed the cap set at launch. Nobody, including the owner, can change it.
/// The project page (description, picture, links) can be updated by the owner; every change is logged.
contract Lakalimax is ERC20Capped, Ownable2Step {
    struct Issue {
        uint64 timestamp;
        uint256 amount;
        bytes32 recordHash; // SHA-256 of the lesson record file
        string recordURI;   // where the record can be read
    }

    Issue[] private _issues;
    string private _contractURI;

    event Issued(uint256 indexed number, address indexed to, uint256 amount, bytes32 recordHash, string recordURI);
    event ContractURIUpdated();
    event ProjectPageUpdated(string uri);

    /// @param maxCoins maximum number of whole coins that can ever exist
    constructor(string memory name_, string memory symbol_, uint256 maxCoins, string memory uri_)
        ERC20(name_, symbol_)
        ERC20Capped(maxCoins * 1e18)
        Ownable(msg.sender)
    {
        _contractURI = uri_;
    }

    /// @notice Description, picture and links of the coin (ERC-7572).
    function contractURI() external view returns (string memory) {
        return _contractURI;
    }

    /// @notice Update the description, picture and links. Does not touch the cap, balances or past issues.
    function setContractURI(string calldata uri_) external onlyOwner {
        _contractURI = uri_;
        emit ContractURIUpdated();
        emit ProjectPageUpdated(uri_);
    }

    /// @notice Issue whole coins for one recorded event.
    function issue(address to, uint256 coins, bytes32 recordHash, string calldata recordURI) external onlyOwner {
        require(coins > 0, "No coins");
        require(recordHash != bytes32(0), "No record");
        uint256 amount = coins * 1e18;
        _issues.push(Issue(uint64(block.timestamp), amount, recordHash, recordURI));
        emit Issued(_issues.length, to, amount, recordHash, recordURI);
        _mint(to, amount);
    }

    function issueCount() external view returns (uint256) {
        return _issues.length;
    }

    /// @param number issue number, starting from 1
    function getIssue(uint256 number) external view returns (Issue memory) {
        return _issues[number - 1];
    }
}
